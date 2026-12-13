#!/usr/bin/env python3
"""Generate ag_task13 v2 input pack under target/, target.zip, and metadata.json.

Produces all 11 files in target/ strictly from core.simulate_world(SEED):
  - Clean commercial Schedule BV-FFR-2028 PDF (no 7-file whitelist, pins standard 8,760-hr contract year & exact WHAT reporting fields)
  - Organic daytime interleaved commissioning logs with realistic Alberta seasonal temperatures and pmu_audit_mw
  - Varied gateway_seq increments and non-mechanical abort/distractor patterns
"""
import csv
import datetime as dt
import json
import math
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
sys.path.insert(0, HERE)

import core  # noqa: E402
import etl_template  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Bow Valley Hydrogen & Storage Corp."
EDM_TZ = ZoneInfo("America/Edmonton")
UTC = dt.timezone.utc
START_UTC = dt.datetime(2025, 1, 1, 0, 0, tzinfo=UTC)

# Mary Martinez is Commercial Dispatch Lead (PDF approver); field ops use the remaining 7 personnel
FIELD_TECHS = [
    "William McDonald",
    "Patricia Young",
    "Donna Rodriguez",
    "Krystal Robbins",
    "Jessica Simmons",
    "Richard Bentley",
    "Andrew Castillo",
]

WATER_TECHS = [
    "Trevor Patel",
    "Hannah Brooks",
    "Colin Fraser",
    "Nadia Kowalski",
]


def _fmt_local_ts(ts_utc: dt.datetime, use_slash: bool = False, extra_sec: int = 0) -> str:
    local_dt = (ts_utc + dt.timedelta(seconds=extra_sec)).astimezone(EDM_TZ)
    off = local_dt.strftime("%z")
    off_fmt = f"{off[:3]}:{off[3:]}"
    if use_slash:
        return local_dt.strftime("%Y/%m/%d %H:%M:%S") + off_fmt
    return local_dt.strftime("%Y-%m-%d %H:%M:%S") + off_fmt


def _batch_for(ts_utc: dt.datetime, rev: int = 1) -> str:
    q = (ts_utc.month - 1) // 3 + 1
    return f"EXP-{ts_utc.year}Q{q}-R{rev}"


def _write_commissioning_csv(world, rng):
    path = os.path.join(TARGET_DIR, "commissioning_ramp_tests_2025_2027.csv")
    amb_series = world["s3_hours"]["amb_temp"]
    n_valid = len(world["s1_rows"])

    # Assign interleaved daytime Mountain Time test timestamps across 2025-2027 (08:00-16:30 local)
    perm = rng.permutation(n_valid)
    day_offsets = np.sort(rng.integers(5, 1085, size=n_valid))
    local_hours = rng.integers(8, 17, size=n_valid)
    local_mins = rng.integers(0, 55, size=n_valid)

    rows_out = []
    seq_cur = 64780
    for chrono_i in range(n_valid):
        rec = world["s1_rows"][int(perm[chrono_i])]
        bank, mod_id, rep, nom_mw, ver_mw, pmu_audit = rec
        d_local = dt.date(2025, 1, 1) + dt.timedelta(days=int(day_offsets[chrono_i]))
        dt_local = dt.datetime(d_local.year, d_local.month, d_local.day, int(local_hours[chrono_i]), int(local_mins[chrono_i]), tzinfo=EDM_TZ)
        ts_utc = dt_local.astimezone(UTC)
        h_idx = max(0, min(26279, int((ts_utc - START_UTC).total_seconds()) // 3600))
        amb_c = float(amb_series[h_idx] + rng.normal(0.0, 0.4))

        seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536
        test_id = f"CRT-{ts_utc.year}-{chrono_i+1:04d}"
        op_name = FIELD_TECHS[int(rng.integers(0, len(FIELD_TECHS)))]

        use_kw = bool(rng.random() < 0.18)
        unit_tok = "kW" if use_kw else "MW"
        mult = 1000.0 if use_kw else 1.0
        use_slash = bool(rng.random() < 0.25)
        pmu_str = "" if pmu_audit is None else f"{pmu_audit:.4f}"

        if rng.random() < 0.14:
            stale_seq = (seq_cur - int(rng.integers(1, 4))) % 65536
            stale_ver = ver_mw + float(rng.normal(0.0, 0.22))
            jitter_s = int(rng.integers(1, 5))
            rows_out.append([
                test_id, bank, mod_id,
                _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=jitter_s),
                f"{nom_mw * mult:.4f}", f"{stale_ver * mult:.4f}", unit_tok,
                pmu_str, f"{amb_c:.2f}", op_name, "REPLAY_SYNC", stale_seq, _batch_for(ts_utc, rev=0),
            ])

        rows_out.append([
            test_id, bank, mod_id,
            _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
            f"{nom_mw * mult:.4f}", f"{ver_mw * mult:.4f}", unit_tok,
            pmu_str, f"{amb_c:.2f}", op_name, "VALID", seq_cur, _batch_for(ts_utc, rev=1),
        ])

        if rng.random() < 0.11:
            ab_min = int(rng.integers(9, 41))
            ab_ts = ts_utc - dt.timedelta(minutes=ab_min)
            ab_ver = float(np.clip(rng.uniform(0.7, 3.1), 0.5, 3.5))
            rows_out.append([
                f"CRT-DRY-{chrono_i+1:04d}", bank, mod_id,
                _fmt_local_ts(ab_ts, use_slash=use_slash, extra_sec=int(rng.integers(0, 45))),
                f"{nom_mw:.4f}", f"{ab_ver:.4f}", "MW",
                "", f"{amb_c:.2f}", op_name, "DRY_RUN_ABORT", (seq_cur - int(rng.integers(2, 9))) % 65536, _batch_for(ts_utc, rev=1),
            ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "test_id", "bank_id", "module_id", "test_ts_local",
            "nominal_rating", "verified_reading", "reading_unit",
            "pmu_audit_mw", "ambient_temp_c", "operator_name",
            "test_status", "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_aeso_clearing_csv(world, rng):
    path = os.path.join(TARGET_DIR, "aeso_ffr_clearing_hourly_2025_2027.csv")
    flat = []
    for tr in core.TRANCHES:
        h = world["s2_hist"][tr]
        for i in range(len(h["base"])):
            flat.append((tr, float(h["load_z"][i]), float(h["base"][i]), float(h["rm"][i]), float(h["spread"][i])))
    perm = rng.permutation(len(flat))

    rows_out = []
    seq_cur = 48120
    for h_idx in range(len(flat)):
        tr, lz, base_c, rm_mw, sp_c = flat[int(perm[h_idx])]
        ts_utc = START_UTC + dt.timedelta(hours=h_idx)
        seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536
        sid = f"AESO-{ts_utc.strftime('%Y%m%d%H')}"
        use_slash = bool(rng.random() < 0.16)

        if rng.random() < 0.08:
            stale_seq = (seq_cur - int(rng.integers(1, 3))) % 65536
            jitter_s = int(rng.integers(1, 6))
            stale_sp = float(max(4.0, sp_c + rng.normal(0.0, 3.8)))
            rows_out.append([
                sid, h_idx, _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=jitter_s),
                tr, f"{lz:.5f}", f"{base_c:.4f}", f"{rm_mw:.3f}", f"{stale_sp:.4f}",
                "REPLAY_SYNC", stale_seq, _batch_for(ts_utc, rev=0),
            ])

        rows_out.append([
            sid, h_idx, _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
            tr, f"{lz:.5f}", f"{base_c:.4f}", f"{rm_mw:.3f}", f"{sp_c:.4f}",
            "VALID", seq_cur, _batch_for(ts_utc, rev=1),
        ])

        if rng.random() < 0.005:
            ab_rm = float(rng.uniform(720.0, 1180.0))
            ab_sp = float(rng.uniform(140.0, 290.0))
            rows_out.append([
                f"AESO-TEST-{h_idx:05d}", h_idx, _fmt_local_ts(ts_utc, use_slash=False, extra_sec=int(rng.integers(6, 25))),
                tr, f"{lz:.5f}", f"{base_c:.4f}", f"{ab_rm:.3f}", f"{ab_sp:.4f}",
                "DRY_RUN_ABORT", (seq_cur - int(rng.integers(3, 11))) % 65536, _batch_for(ts_utc, rev=1),
            ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "settlement_id", "hour_index", "local_ts", "wind_tranche",
            "load_index_z", "base_pool_cad_mwh", "reserve_margin_mw",
            "ffr_spread_cad_mwh", "feed_status", "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_dcs_trips_csv(world, rng):
    path = os.path.join(TARGET_DIR, "dcs_curtailment_trips_2025_2027.csv")
    rows_out = []
    seq_cur = 64870
    for idx, ev in enumerate(world["s3_events"]):
        h_idx, sev_mwh, dur_min, thd_pct, amb_c, _diff_p = ev
        min_in_hr = int(rng.integers(1, 56))
        ts_utc = START_UTC + dt.timedelta(hours=int(h_idx), minutes=min_in_hr)
        ev_id = f"DCS-{ts_utc.year}-{idx+1:05d}"
        seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536
        use_slash = bool(rng.random() < 0.22)

        if rng.random() < 0.15:
            stale_seq = (seq_cur - int(rng.integers(1, 3))) % 65536
            rows_out.append([
                ev_id, _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=int(rng.integers(1, 5))),
                "FAST_TRIP_CURTAIL", f"{max(1.0, sev_mwh + rng.normal(0.0, 1.8)):.4f}",
                f"{dur_min:.2f}", f"{thd_pct:.3f}", f"{amb_c:.2f}",
                "REPLAY_SYNC", stale_seq, _batch_for(ts_utc, rev=0),
            ])

        rows_out.append([
            ev_id, _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
            "FAST_TRIP_CURTAIL", f"{sev_mwh:.4f}",
            f"{dur_min:.2f}", f"{thd_pct:.3f}", f"{amb_c:.2f}",
            "VALID", seq_cur, _batch_for(ts_utc, rev=1),
        ])

        if rng.random() < 0.07:
            drill_ts = ts_utc + dt.timedelta(minutes=int(rng.integers(1, 9)), seconds=int(rng.integers(0, 50)))
            rows_out.append([
                f"DCS-DRILL-{idx+1:05d}", _fmt_local_ts(drill_ts, use_slash=False, extra_sec=0),
                "FAST_TRIP_CURTAIL", f"{float(rng.uniform(2.0, 12.0)):.4f}",
                f"{float(rng.uniform(4.0, 11.0)):.2f}", f"{thd_pct:.3f}", f"{amb_c:.2f}",
                "DRY_RUN_ABORT", (seq_cur - int(rng.integers(2, 8))) % 65536, _batch_for(ts_utc, rev=1),
            ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "event_id", "event_ts_local", "alarm_code",
            "curtailment_mwh", "duration_min", "grid_thd_pct",
            "ambient_temp_c", "dcs_status", "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_historian_pressure_csv(world, rng):
    path = os.path.join(TARGET_DIR, "process_historian_pressure_2025_2027.csv")
    hrs = world["s3_hours"]
    n_hrs = hrs["n_hrs"]
    diff_p = hrs["diff_p"]
    grid_thd = hrs["grid_thd"]
    amb_temp = hrs["amb_temp"]

    rows_out = []
    seq_cur = 49310
    for h_idx in range(n_hrs):
        ts_utc = START_UTC + dt.timedelta(hours=h_idx)
        seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536
        tag_id = f"PI-DP-{h_idx:06d}"
        use_slash = bool(rng.random() < 0.14)

        if rng.random() < 0.07:
            stale_seq = (seq_cur - int(rng.integers(1, 3))) % 65536
            jitter_s = int(rng.integers(1, 6))
            stale_dp = float(np.clip(diff_p[h_idx] + rng.normal(0.0, 0.08), 0.3, 3.0))
            rows_out.append([
                tag_id, h_idx, _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=jitter_s),
                f"{stale_dp:.4f}", f"{grid_thd[h_idx]:.3f}", f"{amb_temp[h_idx]:.2f}",
                "REPLAY_SYNC", stale_seq, _batch_for(ts_utc, rev=0),
            ])

        rows_out.append([
            tag_id, h_idx, _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
            f"{diff_p[h_idx]:.4f}", f"{grid_thd[h_idx]:.3f}", f"{amb_temp[h_idx]:.2f}",
            "GOOD", seq_cur, _batch_for(ts_utc, rev=1),
        ])

        if rng.random() < 0.0045:
            ab_dp = float(rng.uniform(0.02, 0.25))
            rows_out.append([
                f"PI-CAL-{h_idx:06d}", h_idx, _fmt_local_ts(ts_utc, use_slash=False, extra_sec=int(rng.integers(8, 28))),
                f"{ab_dp:.4f}", f"{grid_thd[h_idx]:.3f}", f"{amb_temp[h_idx]:.2f}",
                "DRY_RUN_ABORT", (seq_cur - int(rng.integers(3, 10))) % 65536, _batch_for(ts_utc, rev=1),
            ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "historian_tag_id", "hour_index", "local_ts",
            "stack_diff_pressure_bar", "grid_thd_pct", "ambient_temp_c",
            "tag_quality", "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_2028_outlook_csv(world, rng):
    path = os.path.join(TARGET_DIR, "aeso_2028_wind_reserve_outlook.csv")
    flat = []
    for tr in core.TRANCHES:
        p = world["s2_plan"][tr]
        for i in range(len(p["base"])):
            flat.append((tr, float(p["load_z"][i]), float(p["base"][i]), float(p["rm"][i])))
    perm = rng.permutation(len(flat))
    month_hours = [744, 672, 744, 720, 744, 720, 744, 744, 720, 744, 720, 744]  # standard 8,760-hr bilateral contract year
    month_tags = []
    for m_idx, mh in enumerate(month_hours, start=1):
        month_tags.extend([f"2028-{m_idx:02d}"] * mh)

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "contract_hour_idx", "settlement_month", "wind_tranche",
            "load_index_z", "base_pool_cad_mwh", "reserve_margin_mw",
        ])
        for h_idx in range(len(flat)):
            tr, lz, base_c, rm_mw = flat[int(perm[h_idx])]
            w.writerow([h_idx, month_tags[h_idx], tr, f"{lz:.5f}", f"{base_c:.4f}", f"{rm_mw:.3f}"])
    return path


def _style_header(ws, max_col):
    fill = PatternFill("solid", fgColor="1E3A5F")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, max_col + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 24


def _write_dispatch_envelope_xlsx():
    path = os.path.join(TARGET_DIR, "plant_dispatch_envelope_2028.xlsx")
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "Module_Inventory"
    ws1.append(["module_id", "bank_id", "install_vintage", "stack_generation", "nominal_ffr_ramp_mw", "bay_location"])
    _style_header(ws1, 6)

    vintages = {"Bank_A": ("2024-Q2", "Gen-1 Alkaline/LFP", "North Bay"),
                "Bank_B": ("2024-Q3", "Gen-1B Alkaline/LFP", "Central Bay"),
                "Bank_C": ("2024-Q4", "Gen-2 Upgraded Pilot", "South Bay")}
    row_i = 2
    for bank in core.BANK_NAMES:
        vint, gen, bay = vintages[bank]
        for m_i in range(core.N_MOD_PER_BANK):
            mod_id = f"{bank[-1]}-M{m_i+1:02d}"
            ws1.append([mod_id, bank, vint, gen, core.NOMINAL_MW_PER_MOD, f"{bay} Slot {m_i+1}"])
            ws1.cell(row=row_i, column=5).number_format = "0.00"
            row_i += 1

    ws1.append(["Facility Total", "All 3 Banks", "", "24 Active Modules", "=SUM(E2:E25)", "Strathmore Campus"])
    for col in range(1, 7):
        ws1.cell(row=row_i, column=col).font = Font(name="Calibri", size=10, bold=True)
    ws1.cell(row=row_i, column=5).number_format = "0.00"
    for col_l, w in (("A", 16), ("B", 14), ("C", 16), ("D", 22), ("E", 20), ("F", 20)):
        ws1.column_dimensions[col_l].width = w

    ws2 = wb.create_sheet("Dispatch_Envelope_2028")
    ws2.append([
        "tier_code", "commitment_mw", "high_pressure_standby_share",
        "annual_high_pressure_hours", "operating_mode_note",
    ])
    _style_header(ws2, 5)
    mode_notes = {
        "T040": "Full-load hydrogen production; battery handles primary FFR headroom",
        "T060": "High-load electrolysis with minor evening BESS reserve allocation",
        "T080": "Balanced electrolysis dispatch with scheduled evening headroom buffering",
        "T100": "Moderate low-load standby buffering across peak wind-ramping intervals",
        "T120": "Extended low-load electrolyzer standby to preserve rapid downward/upward arrest band",
        "T140": "Continuous near-standby electrolyzer posture across majority of contract year",
    }
    for idx, t in enumerate(core.TIERS, start=2):
        ws2.append([t, core.TIER_MW[t], core.W_HIGH_P[t], f"=8760*C{idx}", mode_notes[t]])
        ws2.cell(row=idx, column=2).number_format = "0.0"
        ws2.cell(row=idx, column=3).number_format = "0.00"
        ws2.cell(row=idx, column=4).number_format = "#,##0.0"
    for col_l, w in (("A", 12), ("B", 16), ("C", 28), ("D", 26), ("E", 58)):
        ws2.column_dimensions[col_l].width = w

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="William McDonald",
        last_by="Mary Martinez",
        created="2028-01-07T16:22:14Z",
        modified="2028-01-10T18:45:09Z",
        title="Bow Valley 2028 Module Inventory and Dispatch Operating Envelope",
        excel=True,
        company=ORG,
    )
    return path


def _write_schedule_pdf():
    path = os.path.join(TARGET_DIR, "schedule_bv_ffr_2028.pdf")

    s_title = ParagraphStyle("title", fontName="Helvetica", fontSize=14, leading=18, textColor=colors.HexColor("#143642"), spaceAfter=4)
    s_h2 = ParagraphStyle("h2", fontName="Helvetica", fontSize=11, leading=14, textColor=colors.HexColor("#143642"), spaceBefore=10, spaceAfter=4)
    s_body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.2, leading=13, textColor=colors.HexColor("#1B262C"), spaceAfter=5)
    s_th = ParagraphStyle("th", fontName="Helvetica", fontSize=8.8, leading=11, textColor=colors.HexColor("#143642"))
    s_td = ParagraphStyle("td", fontName="Helvetica", fontSize=8.8, leading=11, textColor=colors.HexColor("#1B262C"))

    hdr_box = Table(
        [[Paragraph("<b>BOW VALLEY HYDROGEN &amp; STORAGE CORP.</b><br/>Schedule BV-FFR-2028: 2028 AESO Firm Fast Frequency Response Bilateral Bid Terms", s_title)]],
        colWidths=[174 * mm],
    )
    hdr_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#DCE6EE")),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#143642")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    meta_tbl = Table(
        [
            [Paragraph("<b>Document ID:</b> BV-FFR-2028-REV1", s_td), Paragraph("<b>Contract Basis:</b> Standard 8,760-hr Annual Block (excl. Feb 29)", s_td)],
            [Paragraph("<b>Issuing Desk:</b> Commercial Power Market &amp; Dispatch", s_td), Paragraph("<b>Issue Date:</b> 2028-01-08 (As-of 2028-01-12)", s_td)],
            [Paragraph("<b>Approved By:</b> Mary Martinez, Commercial Dispatch Lead", s_td), Paragraph("<b>Currency &amp; Market:</b> CAD / Alberta Electric System Operator (AESO)", s_td)],
        ],
        colWidths=[87 * mm, 87 * mm],
    )
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F8FA")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C9D4")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    param_rows = [
        [Paragraph("<b>Parameter</b>", s_th), Paragraph("<b>Symbol</b>", s_th), Paragraph("<b>Filed Value</b>", s_th), Paragraph("<b>Contractual Basis</b>", s_th)],
        [Paragraph("Discrete Annual Bid Tiers", s_td), Paragraph("K", s_td), Paragraph("40, 60, 80, 100, 120, 140 MW", s_td), Paragraph("T040 through T140; single binding election for 2028", s_td)],
        [Paragraph("Bilateral Settlement Share", s_td), Paragraph("alpha", s_td), Paragraph("0.50 (4.38 k-eq-hr/yr)", s_td), Paragraph("Annual net availability margin per committed MW", s_td)],
        [Paragraph("Shortfall &amp; Trip Penalty Rate", s_td), Paragraph("P_pen", s_td), Paragraph("CAD 5,200 / MWh", s_td), Paragraph("AESO Firm FFR non-delivery and trip curtailment charge", s_td)],
        [Paragraph("Annual Frequency-Arrest Calls", s_td), Paragraph("N_calls", s_td), Paragraph("340 hr/yr", s_td), Paragraph("Filed 2028 expected aggregate FFR dispatch call duration", s_td)],
        [Paragraph("Operational Delivery SD", s_td), Paragraph("sigma_op", s_td), Paragraph("5.5 MW", s_td), Paragraph("Normal ambient and switching delivery uncertainty eta ~ N(0, sigma_op^2)", s_td)],
        [Paragraph("Trip-to-Call Coincidence Share", s_td), Paragraph("f_coinc", s_td), Paragraph("0.145", s_td), Paragraph("Probability an operating-hour forced curtailment coincides with a call", s_td)],
    ]
    param_tbl = Table(param_rows, colWidths=[44 * mm, 20 * mm, 42 * mm, 68 * mm])
    param_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6EE")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9EB3C2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    story = [
        hdr_box,
        Spacer(1, 6),
        meta_tbl,
        Spacer(1, 6),
        Paragraph("<b>1. Contract Scope and Operational Record Conventions</b>", s_h2),
        Paragraph(
            "<b>1.1 Annual Election.</b> Bow Valley Hydrogen &amp; Storage Corp. must lock in exactly one binding "
            "2028 AESO Firm Fast Frequency Response (FFR) commitment block from the six discrete contract tiers "
            "(T040: 40 MW, T060: 60 MW, T080: 80 MW, T100: 100 MW, T120: 120 MW, T140: 140 MW) prior to the "
            "annual bilateral tender deadline. Split-tier or mid-year step-down elections are not permitted. "
            "Per AESO annual bilateral block convention, contract valuation is standardized on 8,760 hours "
            "(excluding leap day February 29).",
            s_body,
        ),
        Paragraph(
            "<b>1.2 Operational Telemetry Conventions.</b> Historical operational archives span calendar years 2025 "
            "through 2027 (26,280 continuous UTC hours from 2025-01-01 00:00Z through 2027-12-31 23:00Z). Records "
            "flagged DRY_RUN_ABORT represent pre-commissioning or relay test drills and are excluded from engineering "
            "and commercial calculations. Where SCADA or market export feeds contain duplicate transmissions for the "
            "same observation hour or test record, retain only the latest reconciled gateway transmission expressed "
            "in canonical MW and UTC timestamps.",
            s_body,
        ),
        Paragraph("<b>2. Required Component Estimates and Reporting Basis</b>", s_h2),
        Paragraph(
            "<b>2.1 Effective Continuous Fast-Ramp Headroom (C_eff, MW).</b> Sustained fast-ramp delivery capability "
            "reported by module bank (Bank_A, Bank_B, Bank_C) and facility aggregate C_eff across all 24 power-conversion "
            "modules (6.75 MW nominal rating per module in plant_dispatch_envelope_2028.xlsx) under sustained operational "
            "delivery.",
            s_body,
        ),
        Paragraph(
            "<b>2.2 Projected 2028 Annual Net Clearing Margin (R_net, CAD k/MW-yr).</b> Expected 2028 hourly FFR "
            "clearing spreads (CAD/MWh) reported by AESO wind tranche (Low_Wind, Moderate_Wind, High_Wind) across the "
            "8,760 standard contract hours in aeso_2028_wind_reserve_outlook.csv, converted to annual net availability "
            "margin per committed MW under the bilateral 0.50 settlement share: R_net = 0.50 * (sum over h=1..8760 "
            "of E[spread_h]) / 1,000, expressed in CAD thousands per MW-year (4.38 times the 2028 hourly mean spread).",
            s_body,
        ),
        Paragraph(
            "<b>2.3 Forced Curtailment Risk Envelope (E_trip(K), MWh/yr).</b> Expected annual forced curtailment "
            "energy across 8,760 operating hours under each bid tier's filed 2028 plant operating posture in "
            "plant_dispatch_envelope_2028.xlsx (sheet Dispatch_Envelope_2028), reporting the baseline normal-pressure "
            "forced trip intensity (trips per thousand hours), incremental elevated-pressure standby trip intensity "
            "(trips per thousand hours), and expected annual forced curtailment energy E_trip(K) for each candidate tier "
            "as a function of its filed high-pressure standby hour share w_highP(K).",
            s_body,
        ),
        PageBreak(),
        Paragraph("<b>3. Net Annual Contract Valuation and Selection Rule</b>", s_h2),
        Paragraph(
            "<b>3.1 Expected Net Annual Contract Value V(K).</b> For each candidate commitment tier K in "
            "{40, 60, 80, 100, 120, 140} MW, expected net annual contract value in CAD millions equals gross "
            "annual bilateral availability revenue minus expected shortfall and coincident forced-curtailment penalties:",
            s_body,
        ),
        Paragraph(
            "<b>V(K) = (K * R_net / 1,000) - (P_pen / 1,000,000) * [ N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K) ]</b>",
            s_body,
        ),
        Paragraph(
            "where eta ~ Normal(0, sigma_op^2) captures filed operational delivery variability around facility "
            "effective headroom C_eff, so E[max(0, K - C_eff + eta)] = sigma_op * (phi(z) + z * Phi(z)) with "
            "z = (K - C_eff) / sigma_op, and phi / Phi denote the standard normal density and cumulative "
            "distribution functions. Expected annual forced curtailment energy E_trip(K) is evaluated across 8,760 "
            "contract hours under each tier's filed high-pressure standby share w_highP(K).",
            s_body,
        ),
        Spacer(1, 4),
        KeepTogether([param_tbl]),
        Spacer(1, 8),
        Paragraph("<b>3.2 Commercial Decision Rule.</b>", s_h2),
        Paragraph(
            "Bow Valley Commercial Dispatch shall elect the single discrete bid tier K* from T040 through T140 "
            "that maximizes expected net annual contract value V(K) in CAD millions.",
            s_body,
        ),
    ]

    officepdf.build(
        path=path,
        story=story,
        title="Schedule BV-FFR-2028: 2028 AESO Firm Fast Frequency Response Bilateral Bid Terms",
        author="Mary Martinez",
        subject="2028 AESO Firm FFR Commercial Bid Schedule",
        footer="Bow Valley Hydrogen & Storage Corp. | Schedule BV-FFR-2028 | Confidential Commercial Dispatch",
        created=dt.datetime(2028, 1, 8, 15, 14, 0, tzinfo=UTC),
        modified=dt.datetime(2028, 1, 9, 17, 32, 0, tzinfo=UTC),
        producer="LibreOffice 24.8",
        page_of=True,
    )
    return path


def _write_distractors(world, rng):
    amb_2027 = world["s3_hours"]["amb_temp"][17520:26280]  # 2027 hourly realistic Strathmore temperatures

    # 1) Reverse-osmosis demineralized feedwater conductivity daily logs (365 rows, non-mechanical skid/regen)
    p1 = os.path.join(TARGET_DIR, "ro_feedwater_conductivity_2027.csv")
    d0 = dt.date(2027, 1, 1)
    next_regen = int(rng.integers(10, 17))
    with open(p1, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "sample_date", "skid_id", "feed_conductivity_us_cm",
            "permeate_conductivity_us_cm", "silica_ppb", "permeate_flow_m3_hr",
            "resin_regen_flag", "water_tech",
        ])
        for i in range(365):
            dt_i = d0 + dt.timedelta(days=i)
            skid = "RO-SKID-01" if rng.random() < 0.52 else "RO-SKID-02"
            feed_c = float(np.clip(rng.normal(415.0, 28.0), 310.0, 520.0))
            perm_c = float(np.clip(rng.normal(0.085, 0.014), 0.045, 0.160))
            silica = float(np.clip(rng.normal(4.2, 0.9), 1.5, 9.0))
            flow = float(np.clip(rng.normal(24.5, 2.1), 16.0, 31.0))
            regen = "YES" if i == next_regen else "NO"
            if i == next_regen:
                next_regen = i + int(rng.integers(11, 19))
            tech = WATER_TECHS[int(rng.integers(0, len(WATER_TECHS)))]
            w.writerow([dt_i.isoformat(), skid, f"{feed_c:.1f}", f"{perm_c:.4f}", f"{silica:.2f}", f"{flow:.2f}", regen, tech])

    # 2) Liquid-hydrogen cryo-trailer boil-off dispatch logs (420 rows, seasonal Alberta temps & randomized trailers)
    p2 = os.path.join(TARGET_DIR, "lh2_cryo_trailer_boiloff_2027.csv")
    trailers = [f"CRYO-AB-{k:02d}" for k in range(1, 13)]
    destinations = ["Edmonton Refinery Gate", "Calgary Industrial Terminal", "Red Deer Hub", "Lethbridge Logistics Yard"]
    disp_days = np.sort(rng.integers(0, 365, size=420))
    with open(p2, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "dispatch_id", "dispatch_date", "trailer_id", "destination_terminal",
            "loaded_lh2_kg", "ambient_temp_c", "transit_hours", "boiloff_pct_per_day",
        ])
        for i in range(420):
            day_i = int(disp_days[i])
            dt_i = d0 + dt.timedelta(days=day_i)
            tr = trailers[int(rng.integers(0, len(trailers)))]
            dest = destinations[int(rng.integers(0, len(destinations)))]
            kg = float(np.clip(rng.normal(3850.0, 210.0), 3100.0, 4300.0))
            hr_i = min(len(amb_2027) - 1, day_i * 24 + int(rng.integers(7, 18)))
            amb = float(amb_2027[hr_i] + rng.normal(0.0, 0.8))
            hrs = float(np.clip(rng.normal(4.8, 1.4), 1.8, 9.5))
            boil = float(np.clip(0.32 + 0.004 * max(amb, -10.0) + rng.normal(0.0, 0.03), 0.18, 0.58))
            w.writerow([f"LH2-2027-{i+1:04d}", dt_i.isoformat(), tr, dest, f"{kg:.1f}", f"{amb:.1f}", f"{hrs:.2f}", f"{boil:.3f}"])

    # 3) Town of Strathmore industrial raw-water utility tariff workbook
    p3 = os.path.join(TARGET_DIR, "strathmore_utility_water_tariff_2028.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Water_Tariff_2028"
    ws.append(["tier_band", "monthly_volume_m3_min", "monthly_volume_m3_max", "potable_rate_cad_m3", "sewer_surcharge_cad_m3", "effective_date"])
    _style_header(ws, 6)
    bands = [
        ("Band 1 - Base Industrial", 0, 5000, 2.48, 1.12, "2028-01-01"),
        ("Band 2 - Mid Process", 5001, 15000, 2.24, 1.05, "2028-01-01"),
        ("Band 3 - High Volume", 15001, 40000, 1.98, 0.94, "2028-01-01"),
        ("Band 4 - Bulk Electrolysis", 40001, 120000, 1.76, 0.82, "2028-01-01"),
    ]
    for r_i, b in enumerate(bands, start=2):
        ws.append(list(b))
        ws.cell(row=r_i, column=4).number_format = "0.00"
        ws.cell(row=r_i, column=5).number_format = "0.00"
    for col_l, w in (("A", 28), ("B", 22), ("C", 22), ("D", 20), ("E", 22), ("F", 16)):
        ws.column_dimensions[col_l].width = w
    wb.save(p3)
    postprocess.normalize_ooxml(
        p3,
        creator="Donna Rodriguez",
        last_by="Donna Rodriguez",
        created="2027-12-18T14:05:11Z",
        modified="2028-01-04T10:19:42Z",
        title="Strathmore Industrial Water Utility Tariff 2028",
        excel=True,
        company="Town of Strathmore Utilities",
    )
    return [p1, p2, p3]


def _write_metadata_json():
    meta = {
        "task": "ag_task13",
        "version": "v2",
        "organisation": ORG,
        "geography": "Alberta, Canada (Strathmore corridor, AESO market)",
        "currency": "CAD",
        "as_of_date": "2028-01-12",
        "source": "Synthetic operational simulation grounded in Alberta AESO Fast Frequency Response bilateral market structure and green-hydrogen/BESS commissioning telemetry (seed 132028)",
        "pull_date": "2028-01-12",
        "license": "Synthetic dataset generated for Sulfur analytical benchmark evaluation (CC-BY-4.0 / synthetic)",
        "files": {
            "schedule_bv_ffr_2028.pdf": "Governing 2028 AESO Firm FFR bilateral bid schedule and commercial valuation terms",
            "bow_valley_scada_historian_etl.py": "Production pure-stdlib 2025-2027 telemetry and market conformation script",
            "commissioning_ramp_tests_2025_2027.csv": "Raw 2025-2027 commissioning bench and Bank C PMU ramp test export",
            "aeso_ffr_clearing_hourly_2025_2027.csv": "Raw 2025-2027 hourly AESO FFR and pool clearing archive",
            "dcs_curtailment_trips_2025_2027.csv": "Raw 2025-2027 DCS FAST_TRIP_CURTAIL event export",
            "process_historian_pressure_2025_2027.csv": "Raw 2025-2027 hourly stack differential-pressure archive",
            "aeso_2028_wind_reserve_outlook.csv": "Annual 2028 AESO wind-tranche and reserve-margin outlook",
            "plant_dispatch_envelope_2028.xlsx": "2028 24-module inventory and 6-tier operating dispatch envelope",
            "ro_feedwater_conductivity_2027.csv": "Daily reverse-osmosis demineralized feedwater conductivity log",
            "lh2_cryo_trailer_boiloff_2027.csv": "Liquid-hydrogen cryo-trailer dispatch and boil-off log",
            "strathmore_utility_water_tariff_2028.xlsx": "Municipal industrial raw-water utility tariff schedule",
        },
    }
    path = os.path.join(TASK_DIR, "metadata.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return path


def build_pack(seed=core.SEED, out_root=None):
    global TASK_DIR, TARGET_DIR
    orig_task, orig_target = TASK_DIR, TARGET_DIR
    if out_root is not None:
        TASK_DIR = os.path.abspath(out_root)
        TARGET_DIR = os.path.join(TASK_DIR, "target")
    try:
        os.makedirs(TARGET_DIR, exist_ok=True)
        for fn in os.listdir(TARGET_DIR):
            fp = os.path.join(TARGET_DIR, fn)
            if os.path.isfile(fp):
                os.remove(fp)

        world = core.simulate_world(seed)
        rng = np.random.default_rng(seed + 101)

        etl_template.write_etl_script(TARGET_DIR)
        _write_commissioning_csv(world, rng)
        _write_aeso_clearing_csv(world, rng)
        _write_dcs_trips_csv(world, rng)
        _write_historian_pressure_csv(world, rng)
        _write_2028_outlook_csv(world, rng)
        _write_dispatch_envelope_xlsx()
        _write_schedule_pdf()
        _write_distractors(world, rng)
        _write_metadata_json()

        fallback_mtimes = {
            "bow_valley_scada_historian_etl.py": dt.datetime(2028, 1, 6, 19, 14, 22, tzinfo=UTC),
            "commissioning_ramp_tests_2025_2027.csv": dt.datetime(2028, 1, 5, 16, 41, 8, tzinfo=UTC),
            "aeso_ffr_clearing_hourly_2025_2027.csv": dt.datetime(2028, 1, 7, 14, 18, 36, tzinfo=UTC),
            "dcs_curtailment_trips_2025_2027.csv": dt.datetime(2028, 1, 8, 17, 5, 44, tzinfo=UTC),
            "process_historian_pressure_2025_2027.csv": dt.datetime(2028, 1, 8, 21, 12, 18, tzinfo=UTC),
            "aeso_2028_wind_reserve_outlook.csv": dt.datetime(2028, 1, 11, 15, 29, 50, tzinfo=UTC),
            "ro_feedwater_conductivity_2027.csv": dt.datetime(2028, 1, 3, 18, 44, 12, tzinfo=UTC),
            "lh2_cryo_trailer_boiloff_2027.csv": dt.datetime(2028, 1, 4, 20, 7, 26, tzinfo=UTC),
        }
        postprocess.own_mtimes(TARGET_DIR, fallback_mtimes)

        zip_path = os.path.join(TASK_DIR, "target.zip")
        postprocess.zip_folder(TARGET_DIR, zip_path, zone="America/Edmonton")
        return world, zip_path
    finally:
        TASK_DIR, TARGET_DIR = orig_task, orig_target


if __name__ == "__main__":
    _, zp = build_pack()
    files = sorted(os.listdir(TARGET_DIR))
    print(f"Built {len(files)} target files and {zp}")
