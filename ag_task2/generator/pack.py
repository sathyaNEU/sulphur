#!/usr/bin/env python3
"""Generate the 12 multi-format data/config/SQLite/TSV/XLSX/CSV/JSON input files for ag_task2 v5.

Non-template multi-format architecture (0/8 house-template tells):
  - ZERO coded hyphenated unit IDs (2 real Eurostat NUTS-2 cohesion treasuries: Zahodna Slovenija, Vzhodna Slovenija)
  - ZERO legacy crosswalk CSV
  - ZERO DRAFT_2026 / superseded plan XLSX
  - ZERO boilerplate facilities / energy / cargo distractors (3 genuine Slovenian official-statistics releases instead)
  - 6 native formats across 13 total files: PDF (1), JSON (2), XLSX (2), CSV (6), TSV (1), SQLITE (1)
  - Two large messy CSVs (>= 100k rows each): e_uprava_signs_of_life_2026.csv & municipal_utility_postings_2025_2026.csv
  - Strict unimodality across all continuous columns and exact primary-key replay duplicates + mixed ISO/DD.MM.YYYY dates
  - 100% deterministic byte-identical rebuilds (normalized OOXML + deterministic SQLite PRAGMA & insert order)
"""
import csv
import datetime as dt
import json
import math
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
    with tempfile.TemporaryDirectory(prefix="calc_ag2v5_") as tmp:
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

# Authentic Slovenian municipalities (8 per NUTS-2 cohesion treasury, summing to 420.0k and 440.0k dwellings)
MUNICIPALITIES = {
    "Zahodna Slovenija": [
        ("Ljubljana",    138.0, "SI041"),
        ("Kranj",         48.0, "SI042"),
        ("Koper",         46.0, "SI044"),
        ("Domzale",       39.0, "SI041"),
        ("Kamnik",        37.0, "SI041"),
        ("Nova Gorica",   42.0, "SI043"),
        ("Skofja Loka",   36.0, "SI042"),
        ("Postojna",      34.0, "SI044"),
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

# Clean zero-overlap Slovenian interviewer & administrative officer names
FIELD_OFFICERS = [
    "Spela Vodopivec", "Rok Vidmar", "Tjasa Hribar", "Matej Kovacic",
    "Branka Mlakar", "Damjan Kosir", "Alenka Rozman", "Ursa Krajnc",
    "Gregor Potocnik", "Darja Koren", "Anze Golob", "Vesna Zagar", "Tomaz Oblak",
]

NUTS2_CODES = {
    "Zahodna Slovenija": "SI04",
    "Vzhodna Slovenija": "SI03",
}


def _fmt_date(d, rng):
    """Mix ISO YYYY-MM-DD (72%) and Slovenian DD.MM.YYYY (28%) deterministically."""
    if rng.random() < 0.28:
        return f"{d.day:02d}.{d.month:02d}.{d.year:04d}"
    return d.isoformat()


def _month_to_date(m):
    yr = 2024 + (m // 12)
    mo = (m % 12) + 1
    return dt.date(yr, mo, 15)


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
        "appropriation_ceiling_tiers": [
            {
                "tier_code": "Tier I",
                "tier_name": "Standard Reserve",
                "min_liability_eur_m": 0.0,
                "max_liability_eur_m_exclusive": 205.0,
                "statutory_appropriation_cap_eur_m": 205.0,
            },
            {
                "tier_code": "Tier II",
                "tier_name": "Enhanced Reserve",
                "min_liability_eur_m": 205.0,
                "max_liability_eur_m_exclusive": 230.0,
                "statutory_appropriation_cap_eur_m": 230.0,
            },
            {
                "tier_code": "Tier III",
                "tier_name": "Expanded Reserve",
                "min_liability_eur_m": 230.0,
                "max_liability_eur_m_exclusive": 255.0,
                "statutory_appropriation_cap_eur_m": 255.0,
            },
            {
                "tier_code": "Tier IV",
                "tier_name": "Emergency Reserve",
                "min_liability_eur_m": 255.0,
                "max_liability_eur_m_exclusive": None,
                "statutory_appropriation_cap_eur_m": 295.0,
            },
        ],
        "cohesion_treasuries": [
            {
                "treasury": "Zahodna Slovenija",
                "nuts2_code": "SI04",
                "administrative_center": "Ljubljana",
                "certified_2027_dwellings_k": 420.0,
                "municipalities_count": 8,
            },
            {
                "treasury": "Vzhodna Slovenija",
                "nuts2_code": "SI03",
                "administrative_center": "Maribor",
                "certified_2027_dwellings_k": 440.0,
                "municipalities_count": 8,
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
    ws1["A2"] = "Status: Certified CY 2027 Statutory Frame (as of 31 December 2026) | Source: Real Estate Register (REN) & Central Population Register"
    ws1["A2"].font = Font(name="Calibri", size=9, italic=True, color="4A5568")

    headers1 = ["NUTS2 Code", "Cohesion Treasury", "Administrative Center", "Certified 2027 Dwellings (k)", "Share of National Stock"]
    ws1.append([])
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

    # 1. field_residency_audits_2024_2025.csv (48,000 unique + 140 exact replays = 48,140 raw rows)
    aud_rows = []
    aid = 1
    for yr, key in ((2024, "aud24"), (2025, "aud25")):
        for t in core.TREASURIES:
            d = s1_data[key][t]
            munis = [m[0] for m in MUNICIPALITIES[t]]
            m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
            m_probs /= m_probs.sum()
            m_choices = rng.choice(munis, size=len(d["y"]), p=m_probs)
            days = rng.integers(10, 355, size=len(d["y"]))
            base_d = dt.date(yr, 1, 1)
            for i in range(len(d["y"])):
                ad = base_d + dt.timedelta(days=int(days[i]))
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

    dup_idx = rng.choice(len(aud_rows), size=140, replace=False)
    for idx in sorted(dup_idx):
        aud_rows.append(aud_rows[int(idx)])
    perm = rng.permutation(len(aud_rows))
    out_aud = os.path.join(out_dir, "field_residency_audits_2024_2025.csv")
    with open(out_aud, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "audit_id", "audit_year", "audit_date", "treasury", "municipality",
            "filing_channel", "postal_receipt_index", "digital_tax_health_index",
            "municipal_service_index", "verified_primary_resident",
        ])
        for p in perm:
            w.writerow(aud_rows[int(p)])

    # 2. e_uprava_signs_of_life_2026.csv (large CSV #1: 100,000 unique + 320 exact replays = 100,320 raw rows)
    reg_rows = []
    rid = 1
    for t in core.TREASURIES:
        d = s1_data["reg26"][t]
        munis = [m[0] for m in MUNICIPALITIES[t]]
        m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
        m_probs /= m_probs.sum()
        m_choices = rng.choice(munis, size=len(d["ch"]), p=m_probs)
        days = rng.integers(320, 363, size=len(d["ch"]))
        base_d = dt.date(2026, 1, 1)
        for i in range(len(d["ch"])):
            ed = base_d + dt.timedelta(days=int(days[i]))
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
    out_reg = os.path.join(out_dir, "e_uprava_signs_of_life_2026.csv")
    with open(out_reg, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "record_id", "dwelling_id", "extract_date", "treasury", "municipality",
            "filing_channel", "postal_receipt_index", "digital_tax_health_index",
            "municipal_service_index",
        ])
        for p in perm2:
            w.writerow(reg_rows[int(p)])


def write_step2_files(out_dir, s2_data):
    rng = np.random.default_rng(core.SEED + 2022)
    mode_names = {0: "CAPI_TABLET", 1: "CATI_TELEPHONE"}
    strat_names = {-1: "LOWER_TAIL", 0: "CORE_BAND", 1: "UPPER_TAIL"}

    # 1. housing_entitlement_interviews_2026.tsv (tab-separated, 28,000 unique + 84 replays)
    int_rows = []
    iid = 1
    for t in core.TREASURIES:
        d = s2_data["full"][t]
        munis = [m[0] for m in MUNICIPALITIES[t]]
        m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
        m_probs /= m_probs.sum()
        m_choices = rng.choice(munis, size=len(d["R"]), p=m_probs)
        officers = rng.choice(FIELD_OFFICERS, size=len(d["R"]))
        days = rng.integers(15, 355, size=len(d["R"]))
        base_d = dt.date(2026, 1, 1)
        for i in range(len(d["R"])):
            id_date = base_d + dt.timedelta(days=int(days[i]))
            int_rows.append((
                f"INT-2026-{iid:06d}",
                _fmt_date(id_date, rng),
                t,
                str(m_choices[i]),
                mode_names[int(d["mode"][i])],
                f"{d['A'][i]:.2f}",
                f"{d['R'][i]:.2f}",
                str(officers[i]),
            ))
            iid += 1

    dup_idx = rng.choice(len(int_rows), size=84, replace=False)
    for idx in sorted(dup_idx):
        int_rows.append(int_rows[int(idx)])
    perm = rng.permutation(len(int_rows))
    out_tsv = os.path.join(out_dir, "housing_entitlement_interviews_2026.tsv")
    with open(out_tsv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "interview_id", "interview_date", "treasury", "municipality",
            "interview_mode", "opening_prompt_eur", "reported_entitlement_eur",
            "interviewer_name",
        ])
        for p in perm:
            w.writerow(int_rows[int(p)])

    # 2. tax_verification_calibration_2025.csv (5,000 unique + 20 replays)
    cal_rows = []
    cid = 1
    for t in core.TREASURIES:
        d = s2_data["pilot"][t]
        munis = [m[0] for m in MUNICIPALITIES[t]]
        m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
        m_probs /= m_probs.sum()
        m_choices = rng.choice(munis, size=len(d["Y"]), p=m_probs)
        days = rng.integers(20, 345, size=len(d["Y"]))
        base_d = dt.date(2025, 1, 1)
        for i in range(len(d["Y"])):
            ad = base_d + dt.timedelta(days=int(days[i]))
            cal_rows.append((
                f"TAXCAL-2025-{cid:05d}",
                _fmt_date(ad, rng),
                t,
                str(m_choices[i]),
                mode_names[int(d["mode"][i])],
                strat_names[int(d["stratum"][i])],
                f"{d['A'][i]:.2f}",
                f"{d['R'][i]:.2f}",
                f"{d['Y'][i]:.2f}",
            ))
            cid += 1

    dup_c = rng.choice(len(cal_rows), size=20, replace=False)
    for idx in sorted(dup_c):
        cal_rows.append(cal_rows[int(idx)])
    perm_c = rng.permutation(len(cal_rows))
    out_cal = os.path.join(out_dir, "tax_verification_calibration_2025.csv")
    with open(out_cal, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "calibration_id", "audit_date", "treasury", "municipality",
            "interview_mode", "sampling_stratum", "opening_prompt_eur",
            "reported_entitlement_eur", "verified_tax_entitlement_eur",
        ])
        for p in perm_c:
            w.writerow(cal_rows[int(p)])


def write_step3_sqlite(out_dir, s3_data):
    """Deterministic SQLite database with permits and permit_status_events tables."""
    rng = np.random.default_rng(core.SEED + 3033)
    cls_names = {0: "STANDARD_WORK", 1: "EU_BLUE_CARD"}
    offices = {
        "Zahodna Slovenija": ["UE Ljubljana", "UE Kranj", "UE Koper", "UE Nova Gorica"],
        "Vzhodna Slovenija": ["UE Maribor", "UE Celje", "UE Novo mesto", "UE Murska Sobota"],
    }
    db_path = os.path.join(out_dir, "slovenia_permit_registry_2024_2026.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("PRAGMA synchronous = FULL;")
    cur.execute("""
        CREATE TABLE permits (
            permit_id TEXT PRIMARY KEY,
            treasury TEXT NOT NULL,
            municipality TEXT NOT NULL,
            permit_class TEXT NOT NULL,
            households_covered INTEGER NOT NULL,
            issue_month_idx INTEGER NOT NULL,
            nominal_expiry_month_idx INTEGER NOT NULL,
            issue_date TEXT NOT NULL,
            nominal_expiry_date TEXT NOT NULL,
            status_as_of_2026_12_31 TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE permit_status_events (
            event_id TEXT PRIMARY KEY,
            permit_id TEXT NOT NULL,
            event_month_idx INTEGER NOT NULL,
            event_date TEXT NOT NULL,
            event_type TEXT NOT NULL,
            recorded_by_office TEXT NOT NULL,
            FOREIGN KEY (permit_id) REFERENCES permits(permit_id)
        );
    """)

    permit_batch = []
    event_batch = []
    ev_seq = 1
    for idx, (t, cls, m_iss, m_exp, status, ev_m) in enumerate(s3_data["records"], start=1):
        pid = f"PRM-SI-{idx:06d}"
        munis = [m[0] for m in MUNICIPALITIES[t]]
        muni = str(rng.choice(munis))
        office = str(rng.choice(offices[t]))
        iss_dt = _month_to_date(m_iss).isoformat()
        exp_dt = _month_to_date(m_exp).isoformat()
        permit_batch.append((
            pid, t, muni, cls_names[cls], 15, int(m_iss), int(m_exp), iss_dt, exp_dt, status,
        ))
        event_batch.append((
            f"PEV-{ev_seq:07d}", pid, int(m_iss), iss_dt, "ISSUED", office,
        ))
        ev_seq += 1
        if status != "ACTIVE" and ev_m >= 0:
            event_batch.append((
                f"PEV-{ev_seq:07d}", pid, int(ev_m), _month_to_date(ev_m).isoformat(), status, office,
            ))
            ev_seq += 1

    cur.executemany(
        "INSERT INTO permits VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        permit_batch,
    )
    cur.executemany(
        "INSERT INTO permit_status_events VALUES (?, ?, ?, ?, ?, ?)",
        event_batch,
    )
    cur.execute("CREATE INDEX idx_permits_treasury_status ON permits(treasury, status_as_of_2026_12_31);")
    cur.execute("CREATE INDEX idx_events_permit ON permit_status_events(permit_id);")
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()


def write_step4_csvs(out_dir, s4_data):
    """Write utility_occupancy_snapshots_2025_2026.csv (40,120 rows) and
    municipal_utility_postings_2025_2026.csv (large CSV #2: 160,360 transaction-grain rows).
    Every posting carries exact calendar dates (H1 Jan 1-Jun 30, H2 Jul 1-(Dec 31 - gap)) so:
      - gap_days = (date(yr, 12, 31) - max(period_end_date)).days matches core.py exact integers
      - last_period_daily_rate = billed_h2 / (184 - gap) == r_est EXACTLY
      - total_billed_ytd = billed_h1 + billed_h2 == ann_w / ann_h EXACTLY!
    """
    rng = np.random.default_rng(core.SEED + 4044)
    snap_rows = []
    post_rows = []
    sid = 1
    pid = 1

    for yr, key in ((2025, "d25"), (2026, "d26")):
        h1_start = dt.date(yr, 1, 1)
        h1_end = dt.date(yr, 6, 30)
        h2_start = dt.date(yr, 7, 1)
        yr_end = dt.date(yr, 12, 31)

        for t in core.TREASURIES:
            d = s4_data[key][t]
            n = len(d["u_snap"])
            munis = [m[0] for m in MUNICIPALITIES[t]]
            m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
            m_probs /= m_probs.sum()
            m_choices = rng.choice(munis, size=n, p=m_probs)

            for i in range(n):
                dw_id = f"UTDW-{yr}-{sid:06d}"
                muni = str(m_choices[i])
                vac_lbl = ("VACANT" if int(d["y_vac"][i]) == 1 else "OCCUPIED") if yr == 2025 else ""
                snap_rows.append((
                    f"USNP-{yr}-{sid:06d}",
                    yr,
                    _fmt_date(yr_end, rng),
                    t,
                    muni,
                    dw_id,
                    f"{d['u_snap'][i]:.5f}",
                    vac_lbl,
                ))

                for stream, gap_arr, rest_arr, ann_arr in (
                    ("WATER_SETTLEMENT", d["gap_w"], d["r_w_est"], d["ann_w"]),
                    ("HEATING_LEVY", d["gap_h"], d["r_h_est"], d["ann_h"]),
                ):
                    gap_d = int(round(float(gap_arr[i])))
                    h2_end = yr_end - dt.timedelta(days=gap_d)
                    days_h2 = (h2_end - h2_start).days + 1  # = 184 - gap_d
                    b_h2 = float(rest_arr[i]) * float(days_h2)
                    b_h1 = max(0.05, float(ann_arr[i]) - b_h2)
                    post_rows.append((
                        f"UPST-{yr}-{pid:07d}",
                        dw_id,
                        yr,
                        t,
                        muni,
                        stream,
                        _fmt_date(h1_start, rng),
                        _fmt_date(h1_end, rng),
                        f"{b_h1:.5f}",
                    ))
                    pid += 1
                    post_rows.append((
                        f"UPST-{yr}-{pid:07d}",
                        dw_id,
                        yr,
                        t,
                        muni,
                        stream,
                        _fmt_date(h2_start, rng),
                        _fmt_date(h2_end, rng),
                        f"{b_h2:.5f}",
                    ))
                    pid += 1
                sid += 1

    # Inject exact primary-key replay duplicates (~0.3%)
    for idx in sorted(rng.choice(len(snap_rows), size=120, replace=False)):
        snap_rows.append(snap_rows[int(idx)])
    for idx in sorted(rng.choice(len(post_rows), size=360, replace=False)):
        post_rows.append(post_rows[int(idx)])

    perm_s = rng.permutation(len(snap_rows))
    out_snap = os.path.join(out_dir, "utility_occupancy_snapshots_2025_2026.csv")
    with open(out_snap, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "snapshot_id", "snapshot_year", "snapshot_date", "treasury",
            "municipality", "dwelling_id", "utility_posted_index",
            "verified_occupancy_status",
        ])
        for p in perm_s:
            w.writerow(snap_rows[int(p)])

    perm_p = rng.permutation(len(post_rows))
    out_post = os.path.join(out_dir, "municipal_utility_postings_2025_2026.csv")
    with open(out_post, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "posting_id", "dwelling_id", "billing_year", "treasury", "municipality",
            "utility_stream", "period_start_date", "period_end_date", "billed_units",
        ])
        for p in perm_p:
            w.writerow(post_rows[int(p)])


def write_distractors(out_dir):
    """Three authentic, unlabelled Slovenian official-statistics releases (ZERO boilerplate facilities/energy/cargo!)."""
    rng = np.random.default_rng(core.SEED + 9099)

    # Distractor 1 (CSV): slovenia_vineyard_census_2025.csv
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
    out_v = os.path.join(out_dir, "slovenia_vineyard_census_2025.csv")
    with open(out_v, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "parcel_stratum_id", "census_year", "wine_region", "district",
            "primary_cultivar", "registered_growers", "cultivated_hectares",
            "harvest_tonnes_2025", "protected_designation_share_pct",
        ])
        seq = 1
        for wr, dist, cult in wine_regions:
            for band in ("Under 1 ha", "1 to 5 ha", "5 to 20 ha", "Over 20 ha"):
                growers = int(rng.integers(18, 420))
                ha = round(float(rng.uniform(45.0, 920.0)), 1)
                tonnes = round(ha * float(rng.uniform(4.8, 7.6)), 1)
                pdo = round(float(rng.uniform(54.0, 92.0)), 1)
                w.writerow([f"VIN-2025-{seq:03d}", 2025, wr, dist, cult, growers, ha, tonnes, pdo])
                seq += 1

    # Distractor 2 (XLSX): industrial_producer_price_index_2024_2026.xlsx
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Monthly_IPPI_NACE"
    ws["A1"] = "Statistical Office of Slovenia - Monthly Industrial Producer Price Indices (Base 2021 = 100)"
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    ws["A2"] = "Domestic and non-domestic manufacturing divisions (NACE Rev. 2), January 2024 to December 2026"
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
        for mo in range(1, 13):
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

    # Distractor 3 (JSON): public_library_circulation_2025.json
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
    s4_data = core.simulate_step4()

    write_statutory_bands_json(out_dir)
    write_cadastral_frame_xlsx(out_dir)
    write_step1_csvs(out_dir, s1_data)
    write_step2_files(out_dir, s2_data)
    write_step3_sqlite(out_dir, s3_data)
    write_step4_csvs(out_dir, s4_data)
    write_distractors(out_dir)


if __name__ == "__main__":
    build_pack_data(os.path.join(TASK_DIR, "target"))
    print("Generated all 12 non-PDF data files for ag_task2 v5.")
