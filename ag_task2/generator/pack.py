#!/usr/bin/env python3
"""Build all 12 data files (3 normalized XLSX + 9 CSV) under ag_task2/target/ for Estonia EMPDRO v4.

Strict anti-leak & realism guarantees:
  - Deterministic from core.simulate_world(core.SEED=7409) + dedicated pack RNG (seed 74091).
  - ZERO precomputed cycle_phase_q column in municipal_canvass_audit_history_2020_2026.csv.
  - ZERO exemption_cap_eur column in dwelling_exemption_audits_2022_2026.csv or parcel_valuation_roll_2026.csv.
  - ZERO true_src / is_cascade column in duplication_incident_bulletins_2022_2026.csv.
  - Two large messy CSVs (>= 48k rows): dwelling_exemption_audits_2022_2026.csv (48,192 raw) and
    daily_district_duplicate_telemetry_2022_2026.csv (73,240 raw).
  - Layer 1 mess: exact primary-key duplicate replays (~0.3%-0.4%), mixed ISO YYYY-MM-DD and Estonian DD.MM.YYYY
    dates, superseded Preliminary_2025_Frame sheet in county_dwelling_frame_2026.xlsx, and 2 non-PDF neutral
    administrative distractors (municipal_street_lighting_energy_2026.xlsx, estonian_port_cargo_throughput_2026.csv).
  - All dates strictly <= 2026-12-30; all XLSX normalized via postprocess.normalize_ooxml with distinct Europe/Tallinn stamps.
"""
import csv
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

TLL = ZoneInfo("Europe/Tallinn")
ORG = "Estonian Municipal Population and Dwelling Register Office"

# Authentic Estonian municipalities (12 per county = 96 total)
MUNI_NAMES = {
    "Harju Urban": [
        "Tallinn Kesklinn", "Tallinn Kristiine", "Tallinn Mustamae", "Tallinn Nomme",
        "Tallinn Haabersti", "Tallinn Pirita", "Tallinn Lasnamae", "Tallinn Pohja-Tallinn",
        "Maardu linn", "Viimsi alevik", "Peetri alevik", "Tabasalu alevik",
    ],
    "Harju Rural": [
        "Rae vald", "Saue vald", "Saku vald", "Harku vald",
        "Juelaehtme vald", "Kuusalu vald", "Anija vald", "Kose vald",
        "Kiili vald", "Laane-Harju vald", "Keila linn", "Loksa linn",
    ],
    "Tartu": [
        "Tartu Kesklinn", "Tartu Annelinn", "Tartu Tammelinna", "Tartu Karlova",
        "Elva vald", "Kambja vald", "Luunja vald", "Kastre vald",
        "Noo vald", "Peipsiaare vald", "Tartu vald", "Kallaste piirkond",
    ],
    "Ida-Viru": [
        "Narva Kesklinn", "Narva Kreenholm", "Kohtla-Jarve Ahtme", "Kohtla-Jarve Jarve",
        "Johvi vald", "Sillamae linn", "Narva-Joesuu linn", "Alutaguse vald",
        "Luganusse vald", "Toila vald", "Kivioli piirkond", "Pussi piirkond",
    ],
    "Parnu": [
        "Parnu Kesklinn", "Parnu Rannarajoon", "Parnu Ulejoe", "Sindi linn",
        "Tori vald", "Haademeeste vald", "Saarde vald", "Pohja-Parnumaa vald",
        "Laaneranna vald", "Kihnu vald", "Audru osavald", "Paikuse osavald",
    ],
    "Laane-Viru": [
        "Rakvere linn", "Tapa vald", "Kadrina vald", "Haljala vald",
        "Vinni vald", "Vaike-Maarja vald", "Viru-Nigula vald", "Rakvere vald",
        "Kunda linn", "Tamsalu piirkond", "Someru piirkond", "Vosu piirkond",
    ],
    "Viljandi": [
        "Viljandi Kesklinn", "Viljandi Mannimae", "Viljandi Paalalinn", "Viljandi vald",
        "Mulgi vald", "Pohja-Sakala vald", "Karksi-Nuia linn", "Abja-Paluoja linn",
        "Suure-Jaani linn", "Vohma linn", "Tarvastu piirkond", "Kolga-Jaani piirkond",
    ],
    "Saare": [
        "Kuressaare Kesklinn", "Kuressaare Ida-Niidu", "Muhu vald", "Ruhnu vald",
        "Orissaare piirkond", "Leisi piirkond", "Kihelkonna piirkond", "Salme piirkond",
        "Valjala piirkond", "Pihtla piirkond", "Kaarma piirkond", "Laimjala piirkond",
    ],
}

COUNTY_REF = [
    ("Harju Urban", "EE001", "Tallinn",    "Jevgeni Drozdov",   "Northern Estonia"),
    ("Harju Rural", "EE002", "Keila",      "Toomas Kostin",     "Northern Estonia"),
    ("Tartu",       "EE008", "Tartu",      "Aleksei Lumiste",   "Southern Estonia"),
    ("Ida-Viru",    "EE007", "Johvi",      "Rein Vahter",       "Northeastern Estonia"),
    ("Parnu",       "EE004", "Parnu",      "Maie Palm",         "Western Estonia"),
    ("Laane-Viru",  "EE006", "Rakvere",    "Jekaterina Maeots", "Central Estonia"),
    ("Viljandi",    "EE009", "Viljandi",   "Anneli Joesaar",    "Southern Estonia"),
    ("Saare",       "EE005", "Kuressaare", "Juri Lehiste",      "Western Islands"),
]


def _fmt_date(d, rng, estonian_prob=0.30):
    if rng.random() < estonian_prob:
        return d.strftime("%d.%m.%Y")
    return d.strftime("%Y-%m-%d")


def _style_sheet(ws, hdr_row=1, num_fmts=None):
    navy = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1A202C")
    thin = Side(border_style="thin", color="CBD5E0")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r in range(hdr_row, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(r, c)
            if r == hdr_row:
                cell.font = hdr_font
                cell.fill = navy
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = body_font
                cell.border = bdr
                if num_fmts and c in num_fmts:
                    cell.number_format = num_fmts[c]
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")
    for col in ws.columns:
        mx = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(mx + 3, 12), 32)


def _write_csv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _save_xlsx(wb, path, author, title, created, modified):
    wb.save(path)
    c_iso = created.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    m_iso = modified.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        path, creator=author, last_by=author,
        created=c_iso, modified=m_iso,
        title=title, excel=True, company=ORG,
    )


def build_pack_data(out_dir):
    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(74091)

    # =========================================================================
    # 1. county_dwelling_frame_2026.xlsx (Active_2026_Frame + excluded Preliminary_2025_Frame)
    # =========================================================================
    wb_fr = openpyxl.Workbook()
    ws_a = wb_fr.active
    ws_a.title = "Active_2026_Frame"
    ws_a.append([
        "county", "frame_status", "registered_occupied_dwellings_k",
        "registered_occupied_dwellings", "municipalities_count",
        "tax_districts_count", "registry_districts_count",
    ])
    for c in core.COUNTIES:
        dk = core.DWELLINGS_K[c]
        ws_a.append([c, "ACTIVE_2026", dk, int(round(dk * 1000)), 12, 15, 5])
    _style_sheet(ws_a, 1, {3: "#,##0.0", 4: "#,##0", 5: "0", 6: "0", 7: "0"})

    ws_p = wb_fr.create_sheet("Preliminary_2025_Frame")
    ws_p.append([
        "county", "frame_status", "registered_occupied_dwellings_k",
        "registered_occupied_dwellings", "municipalities_count",
        "tax_districts_count", "registry_districts_count",
    ])
    for c in core.COUNTIES:
        dk25 = round(core.DWELLINGS_K[c] * float(rng.uniform(0.972, 0.991)), 1)
        ws_p.append([c, "PRELIMINARY_2025", dk25, int(round(dk25 * 1000)), 12, 15, 5])
    _style_sheet(ws_p, 1, {3: "#,##0.0", 4: "#,##0", 5: "0", 6: "0", 7: "0"})

    _save_xlsx(
        wb_fr,
        os.path.join(out_dir, "county_dwelling_frame_2026.xlsx"),
        author="Ene Kiil",
        title="Estonian County Occupied Dwelling Register Frame (CY 2026)",
        created=dt.datetime(2026, 12, 26, 10, 15, 0, tzinfo=TLL),
        modified=dt.datetime(2026, 12, 27, 16, 40, 0, tzinfo=TLL),
    )

    # =========================================================================
    # 2. Step 1: county_canvass_schedule_2026.xlsx + municipal_field_canvass_register_2018_2026.csv
    #    + municipal_canvass_audit_history_2020_2026.csv
    # =========================================================================
    s1 = world["step1"]
    asof_d = dt.date(2026, 12, 31)
    muni_code_map = {}
    muni_full_dates = {}
    muni_cycle_days = {}
    sched_rows = []
    canvass_events = []

    for ci, m_id, cyc_days, q_26 in s1["muni_schedules"]:
        c = core.COUNTIES[ci]
        m_local = m_id - ci * 12
        m_code = f"M{ci+1:02d}{m_local+1:02d}"
        m_name = MUNI_NAMES[c][m_local]
        muni_code_map[m_id] = m_code
        muni_cycle_days[m_id] = cyc_days

        days_el = max(1, min(cyc_days - 1, int(round(q_26 * cyc_days))))
        last_full = asof_d - dt.timedelta(days=days_el)

        sched_rows.append([
            m_code, m_name, c, cyc_days, last_full.strftime("%Y-%m-%d"),
            "2026-12-15", "ACTIVE_2026",
        ])

        # Generate full-canvass dates stepping backwards from last_full to before 2016-01-01
        fc_dates = []
        cur = last_full
        while cur >= dt.date(2015, 1, 1):
            fc_dates.append(cur)
            cur = cur - dt.timedelta(days=cyc_days)
        fc_dates.sort()
        muni_full_dates[m_id] = fc_dates

        for fd in fc_dates:
            if fd >= dt.date(2016, 1, 1):
                canvass_events.append({
                    "municipality_id": m_code,
                    "county": c,
                    "event_date_obj": fd,
                    "event_type": "FULL_CANVASS",
                    "field_team_code": f"FT{ci+1:02d}{(m_local % 4) + 1}",
                    "dwellings_reviewed": int(rng.integers(1400, 6200)),
                })

        # Add realistic interim desk SPOT_CHECK events (do NOT reset physical drift!)
        for k_idx in range(len(fc_dates)):
            start_d = fc_dates[k_idx]
            end_d = fc_dates[k_idx + 1] if k_idx + 1 < len(fc_dates) else dt.date(2026, 12, 28)
            sp = start_d + dt.timedelta(days=int(rng.integers(170, 240)))
            while sp < end_d - dt.timedelta(days=60) and sp <= dt.date(2026, 12, 27):
                if sp >= dt.date(2018, 1, 1):
                    canvass_events.append({
                        "municipality_id": m_code,
                        "county": c,
                        "event_date_obj": sp,
                        "event_type": "SPOT_CHECK",
                        "field_team_code": f"DK{ci+1:02d}{(m_local % 3) + 1}",
                        "dwellings_reviewed": int(rng.integers(80, 260)),
                    })
                sp = sp + dt.timedelta(days=int(rng.integers(200, 290)))

    wb_sc = openpyxl.Workbook()
    ws_sc = wb_sc.active
    ws_sc.title = "Canvass_Schedule_2026"
    ws_sc.append([
        "municipality_id", "municipality_name", "county", "canvass_cycle_days",
        "last_full_canvass_date", "schedule_effective_date", "schedule_status",
    ])
    for r in sched_rows:
        ws_sc.append(r)
    _style_sheet(ws_sc, 1, {4: "#,##0"})
    _save_xlsx(
        wb_sc,
        os.path.join(out_dir, "county_canvass_schedule_2026.xlsx"),
        author="Margus Lepik",
        title="Municipal Field Canvass Cycle Schedule (CY 2026)",
        created=dt.datetime(2026, 12, 27, 11, 20, 0, tzinfo=TLL),
        modified=dt.datetime(2026, 12, 28, 14, 52, 0, tzinfo=TLL),
    )

    canvass_events.sort(key=lambda x: (x["event_date_obj"], x["municipality_id"]))
    ev_rows = []
    for idx, ev in enumerate(canvass_events, start=1):
        ev_rows.append({
            "event_id": f"CNV{10000 + idx * 3 + int(rng.integers(0, 2)):06d}",
            "municipality_id": ev["municipality_id"],
            "county": ev["county"],
            "event_date": _fmt_date(ev["event_date_obj"], rng, estonian_prob=0.28),
            "event_type": ev["event_type"],
            "field_team_code": ev["field_team_code"],
            "dwellings_reviewed": ev["dwellings_reviewed"],
        })
    _write_csv(
        os.path.join(out_dir, "municipal_field_canvass_register_2016_2026.csv"),
        ["event_id", "municipality_id", "county", "event_date", "event_type", "field_team_code", "dwellings_reviewed"],
        ev_rows,
    )

    # Step 1 audits: exact calendar alignment so (audit_date - prev FULL_CANVASS)/cycle_days == q_val!
    aud_rows = []
    min_aud_d = dt.date(2020, 1, 2)
    max_aud_d = dt.date(2026, 12, 28)
    n_s1 = len(s1["cty"])
    for i in range(n_s1):
        ci = int(s1["cty"][i])
        m_id = int(s1["muni"][i])
        qv = float(s1["q"][i])
        yr_pref = int(s1["year"][i])
        cyc = muni_cycle_days[m_id]
        off_d = max(1, min(cyc - 1, int(round(qv * cyc))))
        cands = []
        for fd in muni_full_dates[m_id]:
            cand = fd + dt.timedelta(days=off_d)
            if min_aud_d <= cand <= max_aud_d:
                cands.append(cand)
        assert cands, f"No valid audit date for m_id={m_id} q={qv}"
        # Prefer calendar year closest to simulated yr_pref
        cands.sort(key=lambda d: (abs(d.year - yr_pref), d))
        aud_d = cands[0]
        aud_rows.append({
            "audit_id": f"AUD{200000 + i * 3 + int(rng.integers(0, 2)):07d}",
            "audit_date": _fmt_date(aud_d, rng, estonian_prob=0.30),
            "county": core.COUNTIES[ci],
            "municipality_id": muni_code_map[m_id],
            "sampled_dwellings": int(s1["n_dw"][i]),
            "frame_error_count": int(s1["k_err"][i]),
            "audit_team_zone": f"QZ{ci+1:02d}{int(rng.integers(1, 5))}",
        })
    # Append 96 exact replay duplicates and shuffle
    dup_idx1 = rng.choice(len(aud_rows), size=96, replace=False)
    for j in dup_idx1:
        aud_rows.append(dict(aud_rows[int(j)]))
    perm1 = rng.permutation(len(aud_rows))
    aud_rows = [aud_rows[int(p)] for p in perm1]
    _write_csv(
        os.path.join(out_dir, "municipal_canvass_audit_history_2020_2026.csv"),
        ["audit_id", "audit_date", "county", "municipality_id", "sampled_dwellings", "frame_error_count", "audit_team_zone"],
        aud_rows,
    )

    # =========================================================================
    # 3. Step 2: municipal_tax_parameters_2022_2026.csv + dwelling_exemption_audits_2022_2026.csv (Large CSV #1)
    #    + parcel_valuation_roll_2026.csv
    # =========================================================================
    s2 = world["step2"]
    # Extract exact deterministic (muni_idx, year) -> cap_k from core.py simulation
    td_cap_map = {}
    for i in range(len(s2["muni"])):
        key = (int(s2["muni"][i]), int(s2["year"][i]))
        ck = float(s2["cap_k"][i])
        if key in td_cap_map:
            assert abs(td_cap_map[key] - ck) < 1e-6
        else:
            td_cap_map[key] = ck
    # Also ensure every 2026 roll district is present
    for i in range(len(s2["roll_muni"])):
        key = (int(s2["roll_muni"][i]), 2026)
        ck = float(s2["roll_cap_k"][i])
        if key in td_cap_map:
            assert abs(td_cap_map[key] - ck) < 1e-6
        else:
            td_cap_map[key] = ck

    def _td_code(m_global):
        ci = m_global // 15
        loc = m_global % 15
        return f"TD{ci+1:02d}{loc+1:02d}"

    tax_rows = []
    for ci, c in enumerate(core.COUNTIES):
        for loc in range(15):
            mg = ci * 15 + loc
            tdc = _td_code(mg)
            base_lt = round(float(rng.uniform(0.50, 0.95)), 2)
            base_cs = round(float(rng.uniform(1.25, 1.95)), 2)
            for yr in (2022, 2023, 2024, 2025, 2026):
                ck = td_cap_map[(mg, yr)]
                tax_rows.append({
                    "tax_district_id": tdc,
                    "county": c,
                    "tax_year": yr,
                    "primary_exemption_cap_eur": int(round(ck * 1000.0)),
                    "land_tax_rate_pct": round(min(1.00, base_lt + 0.02 * (yr - 2022)), 2),
                    "commercial_surcharge_pct": round(base_cs + 0.03 * (yr - 2022), 2),
                    "reassessment_batch": "VAL_2026" if yr == 2026 else ("VAL_2024" if yr >= 2024 else "VAL_2022"),
                })
    _write_csv(
        os.path.join(out_dir, "municipal_tax_parameters_2022_2026.csv"),
        [
            "tax_district_id", "county", "tax_year", "primary_exemption_cap_eur",
            "land_tax_rate_pct", "commercial_surcharge_pct", "reassessment_batch",
        ],
        tax_rows,
    )

    channels = ["FIELD_VERIFY", "REGISTRY_DESK"]
    dclasses = ["APARTMENT", "DETACHED", "TERRACED"]
    ex_rows = []
    n_s2 = len(s2["cty"])
    for i in range(n_s2):
        ci = int(s2["cty"][i])
        mg = int(s2["muni"][i])
        yr = int(s2["year"][i])
        max_doy = 360 if yr == 2026 else 364
        d_obj = dt.date(yr, 1, 2) + dt.timedelta(days=int(rng.integers(0, max_doy)))
        ex_rows.append({
            "batch_id": f"EXB{300000 + i * 3 + int(rng.integers(0, 2)):07d}",
            "audit_date": _fmt_date(d_obj, rng, estonian_prob=0.30),
            "tax_year": yr,
            "county": core.COUNTIES[ci],
            "tax_district_id": _td_code(mg),
            "mean_assessed_value_eur": int(round(float(s2["val_k"][i]) * 1000.0)),
            "audited_dwellings": int(s2["n_dw"][i]),
            "misclassified_dwellings": int(s2["k_mis"][i]),
            "audit_channel": channels[int(rng.integers(0, 2))],
            "dwelling_class": dclasses[int(rng.integers(0, 3))],
        })
    # Append 192 exact replay duplicates and shuffle
    dup_idx2 = rng.choice(len(ex_rows), size=192, replace=False)
    for j in dup_idx2:
        ex_rows.append(dict(ex_rows[int(j)]))
    perm2 = rng.permutation(len(ex_rows))
    ex_rows = [ex_rows[int(p)] for p in perm2]
    _write_csv(
        os.path.join(out_dir, "dwelling_exemption_audits_2022_2026.csv"),
        [
            "batch_id", "audit_date", "tax_year", "county", "tax_district_id",
            "mean_assessed_value_eur", "audited_dwellings", "misclassified_dwellings",
            "audit_channel", "dwelling_class",
        ],
        ex_rows,
    )

    roll_rows = []
    n_roll = len(s2["roll_cty"])
    for i in range(n_roll):
        ci = int(s2["roll_cty"][i])
        mg = int(s2["roll_muni"][i])
        dc = dclasses[int(rng.integers(0, 3))]
        area = int(rng.integers(42, 95)) if dc == "APARTMENT" else int(rng.integers(98, 215))
        roll_rows.append({
            "parcel_id": f"PRL26{400000 + i * 3 + int(rng.integers(0, 2)):07d}",
            "county": core.COUNTIES[ci],
            "tax_district_id": _td_code(mg),
            "assessed_value_eur": int(round(float(s2["roll_val_k"][i]) * 1000.0)),
            "dwelling_class": dc,
            "floor_area_sqm": area,
        })
    _write_csv(
        os.path.join(out_dir, "parcel_valuation_roll_2026.csv"),
        ["parcel_id", "county", "tax_district_id", "assessed_value_eur", "dwelling_class", "floor_area_sqm"],
        roll_rows,
    )

    # =========================================================================
    # 4. Step 3: daily_district_duplicate_telemetry_2022_2026.csv (Large CSV #2)
    #    + duplication_incident_bulletins_2022_2026.csv
    # =========================================================================
    s3 = world["step3"]
    tel = s3["telemetry"]  # (8, 1825)
    start_s3 = dt.date(2022, 1, 1)
    assert (dt.date(2026, 12, 30) - start_s3).days + 1 == tel.shape[1]

    dist_base_off = np.array([-0.80, -0.40, 0.00, 0.40, 0.80])
    tel_rows = []
    tid = 0
    for t in range(tel.shape[1]):
        d_obj = start_s3 + dt.timedelta(days=t)
        for ci, c in enumerate(core.COUNTIES):
            cty_val = float(tel[ci, t])
            eps = rng.normal(0.0, 0.42, size=5)
            eps -= eps.mean()
            d_vals = cty_val + dist_base_off + eps
            # Round first 4 to 4 decimals, set 5th so exact mean == round(cty_val, 4)
            r4 = [round(float(x), 4) for x in d_vals[:4]]
            r5 = round(5.0 * round(cty_val, 4) - sum(r4), 4)
            d_final = r4 + [r5]
            base_fil = max(120, int(round(core.DWELLINGS_K[c] * 12.0)))
            for di in range(5):
                tid += 1
                tel_rows.append({
                    "telemetry_id": f"TEL{500000 + tid * 2:07d}",
                    "record_date": _fmt_date(d_obj, rng, estonian_prob=0.28),
                    "county": c,
                    "registry_district_id": f"RD{ci+1:02d}{di+1}",
                    "duplicate_rate_per_10k": f"{d_final[di]:.4f}",
                    "processed_filings": int(rng.integers(int(base_fil * 0.8), int(base_fil * 1.25))),
                })
    # Append 240 exact replay duplicates and shuffle slightly within stream
    dup_idx3 = rng.choice(len(tel_rows), size=240, replace=False)
    for j in dup_idx3:
        tel_rows.append(dict(tel_rows[int(j)]))
    perm3 = rng.permutation(len(tel_rows))
    tel_rows = [tel_rows[int(p)] for p in perm3]
    _write_csv(
        os.path.join(out_dir, "daily_district_duplicate_telemetry_2022_2026.csv"),
        ["telemetry_id", "record_date", "county", "registry_district_id", "duplicate_rate_per_10k", "processed_filings"],
        tel_rows,
    )

    bul_rows = []
    for bi, b in enumerate(s3["bulletins"], start=1):
        ad = start_s3 + dt.timedelta(days=int(b["day"]))
        bul_rows.append({
            "bulletin_id": f"BUL{ad.year}{bi:04d}",
            "alert_date": ad.strftime("%Y-%m-%d"),
            "primary_alert_county": core.COUNTIES[int(b["alert_cty"])],
            "peak_excess_per_10k": f"{float(b['peak_excess_10k']):.2f}",
            "cumulative_error_impact_5yr_pp": f"{float(b['burden_5yr_pp']):.4f}",
            "bulletin_status": "CERTIFIED",
            "affected_districts_count": int(rng.integers(3, 6)),
        })
    _write_csv(
        os.path.join(out_dir, "duplication_incident_bulletins_2022_2026.csv"),
        [
            "bulletin_id", "alert_date", "primary_alert_county", "peak_excess_per_10k",
            "cumulative_error_impact_5yr_pp", "bulletin_status", "affected_districts_count",
        ],
        bul_rows,
    )

    # =========================================================================
    # 5. estonian_county_reference_2026.csv
    # =========================================================================
    ref_rows = [
        {
            "county": c, "nuts3_code": n3, "administrative_center": ctr,
            "regional_coordinator": coord, "statistical_region": reg,
        }
        for c, n3, ctr, coord, reg in COUNTY_REF
    ]
    _write_csv(
        os.path.join(out_dir, "estonian_county_reference_2026.csv"),
        ["county", "nuts3_code", "administrative_center", "regional_coordinator", "statistical_region"],
        ref_rows,
    )

    # =========================================================================
    # 6. Distractor #2: municipal_street_lighting_energy_2026.xlsx
    # =========================================================================
    wb_lt = openpyxl.Workbook()
    ws_lt = wb_lt.active
    ws_lt.title = "Street_Lighting_2026"
    ws_lt.append([
        "county", "active_luminaires", "led_conversion_share_pct",
        "annual_electricity_mwh", "avg_grid_tariff_eur_mwh", "annual_energy_cost_eur",
    ])
    for c in core.COUNTIES:
        lums = int(round(core.DWELLINGS_K[c] * float(rng.uniform(210, 290))))
        led = round(float(rng.uniform(68.0, 91.0)), 1)
        mwh = round(lums * float(rng.uniform(0.28, 0.36)), 1)
        tar = round(float(rng.uniform(118.0, 142.0)), 2)
        ws_lt.append([c, lums, led, mwh, tar, round(mwh * tar, 2)])
    _style_sheet(ws_lt, 1, {2: "#,##0", 3: "0.0", 4: "#,##0.0", 5: "#,##0.00", 6: "#,##0.00"})
    _save_xlsx(
        wb_lt,
        os.path.join(out_dir, "municipal_street_lighting_energy_2026.xlsx"),
        author="Meelis Olesk",
        title="Estonian Municipal Street Lighting Electricity Summary (2026)",
        created=dt.datetime(2026, 12, 10, 14, 12, 0, tzinfo=TLL),
        modified=dt.datetime(2026, 12, 11, 15, 28, 0, tzinfo=TLL),
    )

    # =========================================================================
    # 7. Distractor #3: estonian_port_cargo_throughput_2026.csv
    # =========================================================================
    ports = [
        ("Muuga Harbour", "Harju Urban", 720.0),
        ("Paldiski South", "Harju Rural", 265.0),
        ("Sillamae Port", "Ida-Viru", 480.0),
        ("Parnu Port", "Parnu", 165.0),
        ("Kunda Port", "Laane-Viru", 142.0),
        ("Roomassaare", "Saare", 46.0),
        ("Virtsu Terminal", "Parnu", 54.0),
        ("Vene-Balti Quay", "Harju Urban", 195.0),
    ]
    port_rows = []
    for m in range(1, 13):
        seas = 1.0 + 0.14 * np.sin(2.0 * np.pi * (m - 3) / 12.0)
        for p_name, cty_n, base_kt in ports:
            dry = round(base_kt * seas * float(rng.uniform(0.45, 0.55)), 1)
            roro = round(base_kt * seas * float(rng.uniform(0.28, 0.36)), 1)
            cont = round(base_kt * seas * float(rng.uniform(0.14, 0.22)), 1)
            port_rows.append({
                "month_2026": f"2026-{m:02d}",
                "port_name": p_name,
                "county": cty_n,
                "dry_bulk_kt": dry,
                "roro_cargo_kt": roro,
                "container_cargo_kt": cont,
                "vessel_calls": max(10, int(round(base_kt * seas * float(rng.uniform(0.20, 0.28))))),
            })
    _write_csv(
        os.path.join(out_dir, "estonian_port_cargo_throughput_2026.csv"),
        ["month_2026", "port_name", "county", "dry_bulk_kt", "roro_cargo_kt", "container_cargo_kt", "vessel_calls"],
        port_rows,
    )
    print(
        f"Built pack data: audits={len(aud_rows)}, canvass_ev={len(ev_rows)}, "
        f"exempt={len(ex_rows)}, roll={len(roll_rows)}, tel={len(tel_rows)}, bul={len(bul_rows)}"
    )


if __name__ == "__main__":
    build_pack_data(os.path.join(TASK_DIR, "target"))
