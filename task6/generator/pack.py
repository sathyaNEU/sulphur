#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 17): Generate all 12 data files (11 CSV + 1 distractor XLSX)
under task6/target/ directly from core.py's frozen RNG draw order (SEED = 61701).

Zero planted tricks, zero method hints, zero hyphenated unit codes, realistic Layer 1 mess
(exact handover duplicates, mixed Polish DD.MM.YYYY / ISO dates, UTF-8 BOM, trailing whitespace,
PRELIMINARY vs RATIFIED 2026 schedule revisions, and two unlabelled Polish operational distractors).
"""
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
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as CORE       # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

F = WD.FILES
START_DATE = dt.date(2023, 1, 1)
START_UTC = dt.datetime(2023, 1, 1, 0, 0, 0)


def _fmt_date(d, polish=False):
    return d.strftime("%d.%m.%Y") if polish else d.strftime("%Y-%m-%d")


def _fmt_utc(hours_offset):
    ts = START_UTC + dt.timedelta(hours=int(hours_offset))
    return ts.strftime("%Y-%m-%dT%H:%M:00Z")


def _write_csv(path, headers, rows, bom=False):
    enc = "utf-8-sig" if bom else "utf-8"
    with open(path, "w", encoding=enc, newline="") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)


def _inject_exact_dups(rows, n_dups, rng_aux):
    """Append n_dups exact duplicate rows at deterministic interleaved positions."""
    idx = rng_aux.choice(len(rows), size=min(n_dups, len(rows)), replace=False)
    out = list(rows)
    for i in sorted(idx):
        out.append(list(rows[int(i)]))
    # Deterministic shuffle of duplicate tail into last quarter so not trivially clustered at EOF
    rng_aux.shuffle(out[-len(idx) * 2:])
    return out, len(idx)


def _write_distractor_power(out_dir, rng_aux):
    """Unlabelled distractor 1: Polish industrial electricity tariff ledger (2023-2025)."""
    voivs = ["Malopolskie", "Dolnoslaskie", "Pomorskie", "Wielkopolskie", "Lubelskie"]
    headers = [
        "tariff_record_id", "billing_month", "voivodeship", "grid_zone",
        "peak_pln_per_mwh", "offpeak_pln_per_mwh", "capacity_levy_pln_per_mwh",
        "cogeneration_fee_pln_per_mwh",
    ]
    rows = []
    rid = 1
    for yr in (2023, 2024, 2025):
        for mo in range(1, 13):
            ym = f"{yr}-{mo:02d}"
            season = 48.0 * np.cos(2.0 * np.pi * (mo - 1) / 12.0)
            for vi, v in enumerate(voivs):
                for gz in ("B23", "A23"):
                    base = 640.0 - 35.0 * (yr - 2023) + season + 12.0 * vi + (0.0 if gz == "B23" else -28.0)
                    pk = round(float(base + rng_aux.normal(0.0, 14.0)), 2)
                    off = round(float(base * 0.72 + rng_aux.normal(0.0, 10.0)), 2)
                    cap = round(float(106.5 + 8.5 * (yr - 2023) + rng_aux.normal(0.0, 1.5)), 2)
                    cog = round(float(4.96 + 0.65 * (yr - 2023)), 2)
                    rows.append([f"PWR{rid:04d}", ym, v, gz, f"{pk:.2f}", f"{off:.2f}", f"{cap:.2f}", f"{cog:.2f}"])
                    rid += 1
    _write_csv(os.path.join(out_dir, F["power_csv"]), headers, rows)
    return len(rows)


def _write_distractor_cullet_xlsx(out_dir, rng_aux):
    """Unlabelled distractor 2: Glass cullet recycling & polishing pad stockroom XLSX."""
    path = os.path.join(out_dir, F["cullet_xlsx"])
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Cullet Shipments"
    ws2 = wb.create_sheet("Pad Stockroom")

    hdr_fill = PatternFill("solid", fgColor="263849")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    h1 = ["Quarter", "Plant Site", "Glass Family", "Recycled Cullet (t)", "Buyer Credit (PLN/t)", "Total Credit (PLN)"]
    ws1.append(h1)
    for col in range(1, len(h1) + 1):
        c = ws1.cell(1, col)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center", vertical="center")

    r_idx = 2
    for yr in (2023, 2024, 2025):
        for q in (1, 2, 3, 4):
            qlbl = f"{yr} Q{q}"
            for ln in WD.LINES:
                site = WD.LINE_META[ln]["site"]
                t_val = round(float(rng_aux.uniform(14.0, 32.0)), 2)
                px = round(float(rng_aux.uniform(410.0, 590.0)), 2)
                tot = round(t_val * px, 2)
                ws1.append([qlbl, site, ln, t_val, px, tot])
                for col in range(1, 7):
                    c = ws1.cell(r_idx, col)
                    c.font = body_font; c.border = bdr
                    if col >= 4:
                        c.number_format = "#,##0.00"
                r_idx += 1

    h2 = ["Month", "Warehouse", "Pad Grade", "Opening Units", "Issued Units", "Unit Cost (PLN)", "Closing Value (PLN)"]
    ws2.append(h2)
    for col in range(1, len(h2) + 1):
        c = ws2.cell(1, col)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center", vertical="center")

    r_idx = 2
    for yr in (2023, 2024, 2025):
        for mo in range(1, 13):
            for wh, grade, ucost in [
                ("Krakow Central", "Polyurethane LP40", 148.50),
                ("Wroclaw Annex", "Cerium Pitch CP12", 212.00),
                ("Gdansk Depot", "Suba Felt SF88", 116.75),
            ]:
                opn = int(rng_aux.integers(140, 290))
                iss = int(rng_aux.integers(30, 95))
                cls = opn - iss
                val = round(cls * ucost, 2)
                ws2.append([f"{yr}-{mo:02d}", wh, grade, opn, iss, ucost, val])
                for col in range(1, 8):
                    c = ws2.cell(r_idx, col)
                    c.font = body_font; c.border = bdr
                    if col in (4, 5):
                        c.number_format = "#,##0"
                    elif col in (6, 7):
                        c.number_format = "#,##0.00"
                r_idx += 1

    for ws in (ws1, ws2):
        ws.freeze_panes = "A2"
        for col in range(1, ws.max_column + 1):
            ws.column_dimensions[get_column_letter(col)].width = 20

    wb.save(path)
    PP.normalize_ooxml(
        path,
        creator=WD.PEOPLE["furnace_lead"],
        last_by=WD.PEOPLE["furnace_lead"],
        created="2025-12-22T09:15:00Z",
        modified="2025-12-23T14:36:48Z",
        title="KZOP Cullet Shipments and Polishing Pad Stockroom Ledger 2023-2025",
        excel=True,
        company=WD.ORG,
    )
    return ws1.max_row - 1 + ws2.max_row - 1


def generate_pack(out_dir):
    """Simulate all four frozen processes with CORE.SEED and write all 12 data files."""
    rng = np.random.default_rng(CORE.SEED)
    # EXACT same draw sequence as core.build_core(SEED)
    hist_runs, sched1_26 = CORE.sim_step1(rng)
    lots_hist, data2, sched2_26 = CORE.sim_step2(rng)
    events3, _ = CORE.sim_step3(rng)
    P4, eps4, maint4 = CORE.sim_step4(rng)

    # Separate auxiliary RNG for Layer 1 formatting, duplicates, and distractors
    rng_aux = np.random.default_rng(CORE.SEED + 999)
    summary = {}

    # -------------------------------------------------------------------------
    # STEP 1 FILES: annealing_birefringence_blanks, kiln_chamber_run_sequence, kiln_campaign_schedule_2026
    # -------------------------------------------------------------------------
    seq_rows = []
    blank_rows = []
    shifts = ["Day", "Swing", "Night"]
    run_id_map = {}
    rid_counter = 1
    bid_counter = 1

    # Assign calendar run dates across 2023-01-02 .. 2025-12-30 (104 runs/yr per chamber -> every 3.5 days)
    for r in hist_runs:
        ch_code = r["chamber"].replace(" ", "")  # KilnA, KilnB, KilnC
        run_id = f"KR{rid_counter:04d}"
        rid_counter += 1
        yr_start = dt.date(r["year"], 1, 1)
        idx_yr = r["run_seq"] % 104
        day_off = int(round(idx_yr * 3.5))
        rdate = yr_start + dt.timedelta(days=min(day_off, 363))
        op_shift = shifts[int(rng_aux.integers(0, 3))]
        seq_rows.append([
            run_id, r["chamber"], r["run_seq"] + 1, _fmt_date(rdate, polish=False),
            r["line"], f"{r['T']:.2f}", f"{r['D']:.2f}", op_shift,
        ])
        for b_val in r["y"]:
            diam = round(float(rng_aux.choice([120.0, 150.0, 180.0, 200.0])), 1)
            use_pl = bool(rng_aux.random() < 0.24)
            # Benign trailing space on ~15% of line_name cells for Layer 1 hygiene
            ln_txt = r["line"] + (" " if rng_aux.random() < 0.14 else "")
            blank_rows.append([
                f"BLK{bid_counter:06d}", run_id, _fmt_date(rdate, polish=use_pl),
                ln_txt, r["chamber"], f"{r['T']:.2f}", f"{r['D']:.2f}",
                f"{diam:.1f}", f"{float(b_val):.4f}",
            ])
            bid_counter += 1

    seq_rows_out, seq_dups = _inject_exact_dups(seq_rows, 24, rng_aux)
    blank_rows_out, blank_dups = _inject_exact_dups(blank_rows, 240, rng_aux)
    _write_csv(
        os.path.join(out_dir, F["kiln_seq_csv"]),
        ["run_id", "kiln_chamber", "chamber_seq", "run_date", "line_name", "soak_celsius", "dwell_hours", "operator_shift"],
        seq_rows_out,
    )
    _write_csv(
        os.path.join(out_dir, F["biref_csv"]),
        ["blank_id", "run_id", "run_date", "line_name", "kiln_chamber", "soak_celsius", "dwell_hours", "blank_diam_mm", "birefringence_nm_cm"],
        blank_rows_out,
        bom=True,
    )
    summary["kiln_seq"] = (len(seq_rows), seq_dups)
    summary["biref_blanks"] = (len(blank_rows), blank_dups)

    # kiln_campaign_schedule_2026.csv: 312 RATIFIED + 312 PRELIMINARY
    ksched_rows = []
    sid = 1
    for r in sched1_26:
        # Superseded PRELIMINARY (flat 552 C)
        ksched_rows.append([
            f"KS{sid:04d}", "PRELIMINARY", WD.PRELIM_DATE, r["chamber"],
            r["run_seq"] + 1, r["line"], "552.00", "12.00",
        ])
        sid += 1
        # RATIFIED 2025-12-12
        ksched_rows.append([
            f"KS{sid:04d}", "RATIFIED", WD.RATIFIED_DATE, r["chamber"],
            r["run_seq"] + 1, r["line"], f"{r['T']:.2f}", f"{r['D']:.2f}",
        ])
        sid += 1
    _write_csv(
        os.path.join(out_dir, F["kiln_sched_csv"]),
        ["sched_id", "revision_status", "ratified_date", "kiln_chamber", "chamber_seq", "line_name", "soak_celsius", "dwell_hours"],
        ksched_rows,
    )
    summary["kiln_sched_2026"] = len(ksched_rows)

    # -------------------------------------------------------------------------
    # STEP 2 FILES: grinding_crack_runs, slurry_lot_certificates, grinding_slurry_schedule_2026
    # -------------------------------------------------------------------------
    suppliers = ["Silesia Abrasives Sp. z o.o.", "Baltic Diamond Powders S.A.", "Vistula CeramTech Sp. z o.o."]
    cert_rows = []
    for lid_idx, (sl_id, vc) in enumerate(sorted(lots_hist.items())):
        sup = suppliers[lid_idx % len(suppliers)]
        grit = int(rng_aux.choice([400, 600, 800, 1200]))
        visc = round(float(rng_aux.uniform(18.0, 34.0)), 1)
        idate = START_DATE + dt.timedelta(days=int(round(lid_idx * 5.8)))
        cert_rows.append([sl_id, sup, grit, f"{visc:.1f}", f"{vc:.2f}", _fmt_date(idate)])

    # Add 24 RATIFIED 2026 slurry lots + 24 PRELIMINARY 2026 slurry lots
    gsched_rows = []
    aid = 1
    lot26_idx = 1
    for ln in WD.LINES:
        q_plan_k = round(WD.PLAN_K[ln] / 4.0, 4)
        for q_row in sched2_26[ln]:
            q = q_row["q"]
            # Preliminary lot & row (different vc / speed / downfeed)
            sl_p = f"SLP{lot26_idx:03d}"
            vc_p = round(q_row["vc"] + 2.5, 2)
            cert_rows.append([
                sl_p, suppliers[lot26_idx % len(suppliers)], 800, "24.5", f"{vc_p:.2f}", WD.PRELIM_DATE,
            ])
            gsched_rows.append([
                f"GS{aid:03d}", "PRELIMINARY", WD.PRELIM_DATE, ln, f"2026 Q{q}",
                sl_p, f"{q_row['v'] - 1.5:.2f}", f"{q_row['f'] - 1.2:.2f}", f"{q_plan_k:.4f}",
            ])
            aid += 1

            # Ratified lot & row
            sl_r = f"SL26{lot26_idx:02d}"
            cert_rows.append([
                sl_r, suppliers[(lot26_idx + 1) % len(suppliers)], 600, "25.0", f"{q_row['vc']:.2f}", WD.RATIFIED_DATE,
            ])
            gsched_rows.append([
                f"GS{aid:03d}", "RATIFIED", WD.RATIFIED_DATE, ln, f"2026 Q{q}",
                sl_r, f"{q_row['v']:.2f}", f"{q_row['f']:.2f}", f"{q_plan_k:.4f}",
            ])
            aid += 1
            lot26_idx += 1

    _write_csv(
        os.path.join(out_dir, F["slurry_cert_csv"]),
        ["slurry_lot_id", "supplier_name", "grit_mesh", "binder_viscosity_cp", "ductile_limit_ms", "lot_issue_date"],
        cert_rows,
    )
    _write_csv(
        os.path.join(out_dir, F["grind_sched_csv"]),
        ["alloc_id", "revision_status", "ratified_date", "line_name", "quarter_2026", "slurry_lot_id",
         "wheel_speed_ms", "downfeed_um", "planned_blanks_k"],
        gsched_rows,
    )

    crack_rows = []
    gid = 1
    for ln in WD.LINES:
        d = data2[ln]
        n = len(d["y"])
        for i in range(n):
            yr = int(d["year"][i])
            # Spread uniformly across the year
            if yr == 2023:
                day_i = int((i * 365) // 1216)
            elif yr == 2024:
                day_i = int(((i - 1216) * 366) // 1218)
            else:
                day_i = int(((i - 2434) * 365) // 1216)
            rdate = dt.date(yr, 1, 1) + dt.timedelta(days=min(day_i, 364))
            load_kw = round(float(3.2 + 0.14 * d["f"][i] + 0.09 * d["v"][i] + rng_aux.normal(0.0, 0.35)), 2)
            use_pl = bool(rng_aux.random() < 0.18)
            crack_rows.append([
                f"GR{gid:06d}", _fmt_date(rdate, polish=use_pl), ln, str(d["lot_id"][i]),
                f"{float(d['v'][i]):.2f}", f"{float(d['f'][i]):.2f}", f"{load_kw:.2f}",
                f"{float(d['y'][i]):.4f}",
            ])
            gid += 1
    crack_rows_out, crack_dups = _inject_exact_dups(crack_rows, 210, rng_aux)
    _write_csv(
        os.path.join(out_dir, F["crack_csv"]),
        ["grind_run_id", "run_date", "line_name", "slurry_lot_id", "wheel_speed_ms", "downfeed_um", "spindle_load_kw", "crack_depth_um"],
        crack_rows_out,
    )
    summary["crack_runs"] = (len(crack_rows), crack_dups)
    summary["slurry_certs"] = len(cert_rows)

    # -------------------------------------------------------------------------
    # STEP 3 FILE: wavefront_historian_events_2023_2025.csv
    # -------------------------------------------------------------------------
    wf_rows = []
    wid = 1
    sensor_heads = {ln: f"IFM{idx+1:02d}" for idx, ln in enumerate(WD.LINES)}
    for ln in WD.LINES:
        ev = events3[ln]
        sh = sensor_heads[ln]
        for t_hr, y_val in zip(ev["t"], ev["y"]):
            wf_rows.append([f"WF{wid:06d}", ln, _fmt_utc(int(t_hr)), f"{float(y_val):.3f}", sh])
            wid += 1
    wf_rows_out, wf_dups = _inject_exact_dups(wf_rows, 260, rng_aux)
    _write_csv(
        os.path.join(out_dir, F["wavefront_csv"]),
        ["event_id", "line_name", "event_timestamp_utc", "wavefront_rms_nm", "sensor_head_id"],
        wf_rows_out,
    )
    summary["wavefront_events"] = (len(wf_rows), wf_dups)

    # -------------------------------------------------------------------------
    # STEP 4 FILES: polishing_scratch_episodes, slurry_loop_particle_telemetry, polishing_maintenance_log
    # -------------------------------------------------------------------------
    ep_rows = []
    for ep in eps4:
        sh_code = shifts[int(rng_aux.integers(0, 3))]
        ep_rows.append([
            f"EP{ep['ep_id']:04d}", _fmt_utc(2 * ep["alarm_tick"]),
            ep["initial_alarm_line"], "; ".join(ep["affected"]),
            f"{ep['scrap']:.2f}", sh_code,
        ])
    ep_rows_out, ep_dups = _inject_exact_dups(ep_rows, 15, rng_aux)
    _write_csv(
        os.path.join(out_dir, F["scratch_ep_csv"]),
        ["episode_id", "alarm_timestamp_utc", "initial_alarm_line", "affected_lines", "scrapped_blanks", "shift_code"],
        ep_rows_out,
    )

    pt_rows = []
    pid = 1
    n_ticks = P4.shape[1]
    for t in range(n_ticks):
        ts_str = _fmt_utc(2 * t)
        press_base = 3.40 + 0.08 * np.sin(2.0 * np.pi * t / (12.0 * 7.0))
        for li, ln in enumerate(WD.LINES):
            p_bar = round(float(press_base + 0.03 * li + rng_aux.normal(0.0, 0.04)), 2)
            pt_rows.append([f"PT{pid:06d}", ts_str, ln, f"{float(P4[li, t]):.2f}", f"{p_bar:.2f}"])
            pid += 1
    pt_rows_out, pt_dups = _inject_exact_dups(pt_rows, 340, rng_aux)
    _write_csv(
        os.path.join(out_dir, F["particle_csv"]),
        ["reading_id", "timestamp_utc", "line_name", "particles_gt05_per_ml", "loop_pressure_bar"],
        pt_rows_out,
    )

    # Maintenance log: episode-overlapping shutdowns + realistic routine scheduled filter swaps across quiet ticks
    maint_rows = []
    mid = 1
    wo_types = ["Filter Cartridge Swap", "Manifold Valve Flush", "Pump Seal Service", "Inline Sensor Rinse"]
    for mv in maint4:
        st_hr = 2 * mv["shut_tick"]
        en_hr = st_hr + int(rng_aux.choice([6, 8, 10]))
        maint_rows.append([
            f"MT{mid:04d}", mv["shut_line"], _fmt_utc(st_hr), _fmt_utc(en_hr),
            wo_types[mid % len(wo_types)],
        ])
        mid += 1
    # Add ~180 routine non-episode maintenance windows so log looks fully natural
    ep_busy = set()
    for ep in eps4:
        for tt in range(max(0, ep["t0"] - 6), min(n_ticks, ep["t0"] + ep["dur"] + 6)):
            ep_busy.add(tt)
    quiet_ticks = [t for t in range(24, n_ticks - 24) if t not in ep_busy]
    chosen_q = sorted(rng_aux.choice(quiet_ticks, size=180, replace=False))
    for qt in chosen_q:
        ln = WD.LINES[int(rng_aux.integers(0, len(WD.LINES)))]
        st_hr = 2 * int(qt)
        en_hr = st_hr + int(rng_aux.choice([4, 6, 8]))
        maint_rows.append([
            f"MT{mid:04d}", ln, _fmt_utc(st_hr), _fmt_utc(en_hr),
            wo_types[mid % len(wo_types)],
        ])
        mid += 1
    # Sort chronologically by shutdown_start_utc and renumber MT0001..
    maint_rows.sort(key=lambda r: (r[2], r[1]))
    for idx_m, mr in enumerate(maint_rows, start=1):
        mr[0] = f"MT{idx_m:04d}"
    _write_csv(
        os.path.join(out_dir, F["maint_csv"]),
        ["maint_id", "line_name", "shutdown_start_utc", "shutdown_end_utc", "work_order_type"],
        maint_rows,
    )
    summary["scratch_eps"] = (len(ep_rows), ep_dups)
    summary["particle_ticks"] = (len(pt_rows), pt_dups)
    summary["maint_rows"] = len(maint_rows)

    # -------------------------------------------------------------------------
    # TWO UNLABELLED POLISH DISTRACTORS
    # -------------------------------------------------------------------------
    summary["power_rows"] = _write_distractor_power(out_dir, rng_aux)
    summary["cullet_rows"] = _write_distractor_cullet_xlsx(out_dir, rng_aux)
    return summary


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    print(generate_pack(out))
