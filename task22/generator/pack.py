#!/usr/bin/env python3
"""task22/generator/pack.py (Architecture 7): Cut all 16 raw operational input files under
task22/target/ strictly from frozen core.py worlds (seed 22701), with realistic Layer 1 mess,
non-constant IDs (H37), anti-sort shuffling, distinct per-file stamps, and container normalization.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core        # noqa: E402
import docs        # noqa: E402
import postprocess  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
ZONES = WD.ZONES
NZ = WD.NZ


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def _style_xlsx_sheet(ws, col_widths, num_fmts):
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1B2430")
    zebra_fill = PatternFill("solid", fgColor="F5F8FB")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws.freeze_panes = "A2"
    ws.views.sheetView[0].showGridLines = True
    for ci, w in enumerate(col_widths, 1):
        col_letter = openpyxl.utils.get_column_letter(ci)
        ws.column_dimensions[col_letter].width = w
    for ci in range(1, len(col_widths) + 1):
        c = ws.cell(row=1, column=ci)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 22
    for ri in range(2, ws.max_row + 1):
        is_alt = (ri % 2 == 1)
        for ci in range(1, len(col_widths) + 1):
            c = ws.cell(row=ri, column=ci)
            c.font = body_font
            if is_alt:
                c.fill = zebra_fill
            c.border = border
            if ci in num_fmts:
                c.number_format = num_fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")


def _build_system1(target_dir, w1):
    """Files 1-4: substation_watch_spells, acpu_commissioning_log, watch_fleet, bay_crosswalk."""
    rng = np.random.default_rng([WD.SEED, 101])
    n_tot = len(w1["z"])
    n_fl = len(w1["z_fleet"])

    # Invert exact physical covariates from frozen w1["X"] and w1["X_fleet"]
    X = w1["X"]
    age_yr = X[:, 0] * 10.0 + 20.0
    load_pct = X[:, 1] * 12.0 + 70.0
    dga_idx = X[:, 2] * 1.1 + 2.6
    v_cat = np.where(X[:, 4] > 0.5, 2, np.where(X[:, 3] > 0.5, 1, 0))
    volt_kv = np.array(WD.VOLT_S1)[v_cat]
    bay_cls_idx = rng.choice(3, size=n_tot, p=[0.44, 0.38, 0.18])

    Xf = w1["X_fleet"]
    age_f = Xf[:, 0] * 10.0 + 20.0
    load_f = Xf[:, 1] * 12.0 + 70.0
    dga_f = Xf[:, 2] * 1.1 + 2.6
    vf_cat = np.where(Xf[:, 4] > 0.5, 2, np.where(Xf[:, 3] > 0.5, 1, 0))
    volt_f = np.array(WD.VOLT_S1)[vf_cat]
    bay_cls_f = rng.choice(3, size=n_fl, p=[0.44, 0.38, 0.18])

    # Non-constant IDs (H37)
    spell_nums = WD.nonconst_id_nums(rng, n_tot + 800, start=40120, step_choices=(1, 2, 3, 5, 7, 9))
    bay_nums = WD.nonconst_id_nums(rng, n_tot + n_fl + 400, start=10400, step_choices=(1, 2, 3, 4, 6, 8))
    leg_nums = WD.nonconst_id_nums(rng, n_tot, start=20100, step_choices=(1, 2, 3, 5, 7))
    comm_nums = WD.nonconst_id_nums(rng, int(np.sum(w1["comm_month"] > 0)) + 400, start=70200, step_choices=(1, 2, 3, 5, 7))

    # Reconstruct exact entry calendar months matching max_obs_m for 2026 and uniform 1..12 for <2026
    eyr = w1["entry_year"]
    entry_m_rand = rng.integers(1, 13, size=n_tot)
    entry_m = np.where(eyr == 2026, 13 - w1["max_obs_m"], entry_m_rand)
    # Realistic full-month day spread (1..28) across entry, end, and commissioning dates
    entry_day = rng.integers(1, 29, size=n_tot)
    end_day_closed = rng.integers(1, 29, size=n_tot)
    comm_day = rng.integers(1, 29, size=n_tot)

    # Pre-2024 spells carry legacy BAY-OLD-* IDs in watch_spells and map 1-to-1 in crosswalk
    is_legacy = eyr < 2024
    # Mixed date formats: legacy pre-2024 rows use DD/MM/YYYY, post-2024 rows use YYYY-MM-DD
    use_dmy = is_legacy

    spell_rows = []
    comm_rows = []
    xwalk_rows = []
    comm_ptr = 0

    for i in range(n_tot):
        zi = int(w1["z"][i])
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        sid = f"SW-{zcode}-{int(spell_nums[i])}"
        canon_bay = f"BAY-{zcode}-{int(bay_nums[i])}"
        if is_legacy[i]:
            leg_bay = f"BAY-OLD-{zcode}-{int(leg_nums[i])}"
            bay_in_spell = leg_bay
            xwalk_rows.append([leg_bay, canon_bay, zname, "2024-01-01"])
        else:
            bay_in_spell = canon_bay

        d_ent = dt.date(int(eyr[i]), int(entry_m[i]), int(entry_day[i]))
        oc = int(w1["outcome"][i])
        em_off = int(w1["end_month"][i]) - 1
        ey_end, em_end = WD.ym_add(int(eyr[i]), int(entry_m[i]), em_off)

        if oc == 1:
            oc_str = "FORCED_TRIP"
            ed_d = min(int(end_day_closed[i]), WD.month_last_day(ey_end, em_end))
            if em_off == 0 and ed_d < d_ent.day:
                ed_d = min(d_ent.day + int(rng.integers(0, max(1, WD.month_last_day(ey_end, em_end) - d_ent.day + 1))), WD.month_last_day(ey_end, em_end))
            d_end = dt.date(ey_end, em_end, ed_d)
            end_str = WD.fmt_date(d_end, dmy=bool(use_dmy[i]))
            mwh_str = f"{w1['sev_mwh'][i]:.4f}"
        elif oc == 2:
            oc_str = "CLEARED_NO_TRIP"
            ed_d = min(int(end_day_closed[i]), WD.month_last_day(ey_end, em_end))
            if em_off == 0 and ed_d < d_ent.day:
                ed_d = min(d_ent.day + int(rng.integers(0, max(1, WD.month_last_day(ey_end, em_end) - d_ent.day + 1))), WD.month_last_day(ey_end, em_end))
            d_end = dt.date(ey_end, em_end, ed_d)
            end_str = WD.fmt_date(d_end, dmy=bool(use_dmy[i]))
            mwh_str = "0.0000"
        else:
            # Complete 12-month cycles (including Jan-Dec 2026 with end_month == 12) close as CYCLE_END_ACTIVE
            if int(eyr[i]) < 2026 or int(w1["end_month"][i]) == 12:
                oc_str = "CYCLE_END_ACTIVE"
                d_end = dt.date(ey_end, em_end, WD.month_last_day(ey_end, em_end))
                end_str = WD.fmt_date(d_end, dmy=bool(use_dmy[i]))
            else:
                oc_str = "OPEN_ACTIVE"
                end_str = ""
            mwh_str = "0.0000"

        ent_str = WD.fmt_date(d_ent, dmy=bool(use_dmy[i]))
        spell_rows.append([
            sid, bay_in_spell, zname, WD.BAY_CLASSES[int(bay_cls_idx[i])],
            int(volt_kv[i]), f"{age_yr[i]:.4f}", f"{load_pct[i]:.4f}", f"{dga_idx[i]:.4f}",
            ent_str, end_str, oc_str, mwh_str, "2027-01-07", "ACTIVE",
        ])

        cm_off = int(w1["comm_month"][i])
        if cm_off > 0:
            cy, cmo = WD.ym_add(int(eyr[i]), int(entry_m[i]), cm_off - 1)
            cd_d = min(int(comm_day[i]), WD.month_last_day(cy, cmo))
            d_comm = dt.date(cy, cmo, cd_d)
            cid = f"ACPU-{zcode}-{int(comm_nums[comm_ptr])}"
            comm_ptr += 1
            # Chronological firmware release rollout by commissioning year
            if cy <= 2022:
                fw = "ACPU-3.2" if (cy == 2021 or cmo <= 6) else "ACPU-3.4"
            elif cy <= 2024:
                fw = "ACPU-3.4" if (cy == 2023 and cmo <= 6) else "ACPU-4.0"
            else:
                fw = "ACPU-4.0" if (cy == 2025 and cmo <= 6) else "ACPU-4.1"
            crew = WD.CREW_CODES[zname][int(rng.integers(0, len(WD.CREW_CODES[zname])))]
            comm_rows.append([
                cid, sid, canon_bay, zname, d_comm.strftime("%Y-%m-%d"), fw, crew, "2027-01-06", "ACTIVE",
            ])

    # Layer-1 mess on watch_spells: 1,620 earlier re-export duplicates + 780 TEST_CANCELLED entries
    dup_idx = rng.choice(n_tot, size=1620, replace=False)
    for di in dup_idx:
        row = list(spell_rows[int(di)])
        row[12] = "2026-12-30"  # older export_date -> superseded by 2027-01-07
        spell_rows.append(row)

    for k in range(780):
        zi = int(rng.integers(0, NZ))
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        sid = f"SW-{zcode}-{int(spell_nums[n_tot + k])}"
        bid = f"BAY-{zcode}-{int(bay_nums[n_tot + n_fl + (k % 380)])}"
        yr_t = int(rng.integers(2022, 2027))
        mo_t = int(rng.integers(1, 13))
        d_t = dt.date(yr_t, mo_t, int(rng.integers(1, 29)))
        spell_rows.append([
            sid, bid, zname, WD.BAY_CLASSES[int(rng.integers(0, 3))],
            int(rng.choice(WD.VOLT_S1)), f"{rng.uniform(5, 34):.4f}",
            f"{rng.uniform(50, 90):.4f}", f"{rng.uniform(1.0, 4.5):.4f}",
            d_t.strftime("%Y-%m-%d"), d_t.strftime("%Y-%m-%d"),
            "CLEARED_NO_TRIP", "0.0000", "2027-01-07", "TEST_CANCELLED",
        ])

    # Layer-1 mess on acpu_commissioning_log: 340 earlier re-export duplicates + 140 TEST_CANCELLED rows
    n_comm_clean = len(comm_rows)
    cdup = rng.choice(n_comm_clean, size=340, replace=False)
    for ci in cdup:
        row = list(comm_rows[int(ci)])
        row[7] = "2026-12-29"
        comm_rows.append(row)
    for k in range(140):
        zi = int(rng.integers(0, NZ))
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        cid = f"ACPU-{zcode}-{int(comm_nums[comm_ptr + k])}"
        yr_t = int(rng.integers(2023, 2027))
        d_t = dt.date(yr_t, int(rng.integers(1, 13)), int(rng.integers(1, 29)))
        fw_t = "ACPU-4.0" if yr_t <= 2024 else "ACPU-4.1"
        comm_rows.append([
            cid, f"SW-{zcode}-{int(spell_nums[n_tot + k])}",
            f"BAY-{zcode}-{int(bay_nums[n_tot + n_fl + (k % 380)])}",
            zname, d_t.strftime("%Y-%m-%d"), fw_t, WD.CREW_CODES[zname][0],
            "2027-01-06", "TEST_CANCELLED",
        ])

    # Watch fleet Dec 2026 (2,530 rows slated for fresh 1 Jan 2027 monitoring cycle; assessment_date in Dec 2026)
    fleet_rows = []
    for i in range(n_fl):
        zi = int(w1["z_fleet"][i])
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        bid = f"BAY-{zcode}-{int(bay_nums[n_tot + i])}"
        a_day = int(rng.integers(1, 31))
        fleet_rows.append([
            bid, zname, WD.BAY_CLASSES[int(bay_cls_f[i])], int(volt_f[i]),
            f"{age_f[i]:.4f}", f"{load_f[i]:.4f}", f"{dga_f[i]:.4f}",
            dt.date(2026, 12, a_day).strftime("%Y-%m-%d"),
        ])

    # Shuffle all four tables to prevent anti-sort tells
    for lst in (spell_rows, comm_rows, fleet_rows, xwalk_rows):
        perm = rng.permutation(len(lst))
        lst[:] = [lst[int(j)] for j in perm]

    _write_csv(
        os.path.join(target_dir, F["watch_spells"]),
        [
            "spell_id", "bay_id", "zone", "bay_class", "voltage_kv",
            "age_yr", "loading_pct", "dga_index", "entry_date", "end_date",
            "spell_outcome", "forced_outage_mwh", "export_date", "record_status",
        ],
        spell_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["acpu_log"]),
        [
            "comm_record_id", "spell_id", "bay_id", "zone", "commissioning_date",
            "firmware_rev", "crew_code", "export_date", "record_status",
        ],
        comm_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["watch_fleet"]),
        [
            "bay_id", "zone", "bay_class", "voltage_kv",
            "age_yr", "loading_pct", "dga_index", "assessment_date",
        ],
        fleet_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["bay_xwalk"]),
        ["legacy_bay_id", "canonical_bay_id", "zone", "migration_date"],
        xwalk_rows,
    )


def _build_system2(target_dir, w2):
    """Files 5-8: corridor_outage_panel, corridor_asset_register, substation_bus_flows, grid_transfer_plan_2027.xlsx."""
    rng = np.random.default_rng([WD.SEED, 102])
    n_c = len(w2["z_c"])
    ny = len(core.S2_YEARS)
    n_p = len(w2["y_p"])

    corr_nums = WD.nonconst_id_nums(rng, n_c, start=3100, step_choices=(1, 2, 3, 5, 7))
    sbus_nums = WD.nonconst_id_nums(rng, n_c, start=14200, step_choices=(1, 2, 3, 4, 6))
    rbus_nums = WD.nonconst_id_nums(rng, n_c, start=51800, step_choices=(1, 2, 3, 5, 7))
    pan_nums = WD.nonconst_id_nums(rng, n_p + 500, start=80100, step_choices=(1, 2, 3, 5, 8))
    flow_nums = WD.nonconst_id_nums(rng, n_c * ny * 4, start=110000, step_choices=(1, 2, 3, 4, 7))

    corr_ids = []
    sbus_ids = []
    rbus_ids = []
    reg_rows = []
    plan_rows = []

    for c in range(n_c):
        zi = int(w2["z_c"][c])
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        cid = f"COR-{zcode}-{int(corr_nums[c])}"
        sbid = f"BUS-{zcode}-{int(sbus_nums[c])}S"
        rbid = f"BUS-{zcode}-{int(rbus_nums[c])}R"
        corr_ids.append(cid)
        sbus_ids.append(sbid)
        rbus_ids.append(rbid)
        reg_rows.append([
            cid, zname, sbid, rbid, int(w2["volt_kv"][c]),
            f"{w2['length_km'][c]:.4f}", f"{w2['rating_mw'][c]:.4f}", f"{w2['age_yr'][c]:.4f}",
        ])
        proj = WD.TRANSFER_PROJECTS[zname][int(rng.integers(0, len(WD.TRANSFER_PROJECTS[zname])))]
        plan_rows.append([
            cid, zname, round(float(w2["delta_27"][c] * 100.0), 4), proj,
        ])

    # Historical corridor outage panel (5,892 clean + 290 earlier re-export duplicates + 90 TEST_CANCELLED)
    panel_rows = []
    for i in range(n_p):
        c = int(w2["c_p"][i])
        zi = int(w2["z_p"][i])
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        pid = f"CPN-{zcode}-{int(pan_nums[i])}"
        y_val = float(w2["y_p"][i])
        ev_cnt = max(1, int(rng.poisson(max(0.8, y_val / 2.2))))
        panel_rows.append([
            pid, corr_ids[c], zname, int(w2["yr_p"][i]), ev_cnt,
            f"{y_val:.4f}", f"{w2['delta_p'][i] * 100.0:.4f}", "2027-01-07", "ACTIVE",
        ])

    pdup = rng.choice(n_p, size=290, replace=False)
    for di in pdup:
        row = list(panel_rows[int(di)])
        row[7] = "2026-12-30"
        panel_rows.append(row)
    for k in range(90):
        c = int(rng.integers(0, n_c))
        zi = int(w2["z_c"][c])
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        panel_rows.append([
            f"CPN-{zcode}-{int(pan_nums[n_p + k])}", corr_ids[c], zname,
            int(rng.choice(core.S2_YEARS)), 0, "0.0000", "0.0000",
            "2027-01-07", "TEST_CANCELLED",
        ])

    # Quarterly SCADA bus flows (23,568 rows = 982 x 6 x 4)
    # Realistic Chilean seasonal load/gen oscillation whose exact 24-quarter (and per-year) mean preserves
    # core.py's exact r_base = (bus_load_base - bus_gen_base) / rating_mw with zero attenuation!
    q_load_seas = np.array([+0.035, +0.015, -0.025, -0.025])  # summer Q1 / winter Q2-Q3 variation, sum = 0
    q_gen_seas = np.array([+0.030, -0.030, -0.020, +0.020])   # solar Q1/Q4 vs hydro Q2/Q3, sum = 0
    flow_rows = []
    f_ptr = 0
    for c in range(n_c):
        zi = int(w2["z_c"][c])
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        rat = float(w2["rating_mw"][c])
        lb = float(w2["bus_load_base"][c])
        gb = float(w2["bus_gen_base"][c])
        # Small year-level zero-sum drift (<= 0.012*rat) + quarter zero-sum noise (<= 0.015*rat)
        # Clamped safely inside positive load/gen bounds, then re-centered so 24-quarter mean is EXACT!
        yr_l = rng.normal(0.0, 0.010 * rat, size=ny)
        yr_l -= np.mean(yr_l)
        yr_g = rng.normal(0.0, 0.010 * rat, size=ny)
        yr_g -= np.mean(yr_g)
        for yi, yr in enumerate(core.S2_YEARS):
            ql = rng.normal(0.0, 0.012 * rat, size=4)
            ql -= np.mean(ql)
            qg = rng.normal(0.0, 0.012 * rat, size=4)
            qg -= np.mean(qg)
            # Keep strictly positive even for lowest gen (0.05*rat)
            max_dev_g = min(0.035 * rat, 0.45 * gb)
            max_dev_l = min(0.045 * rat, 0.45 * lb)
            dev_l = np.clip(yr_l[yi] + q_load_seas * max_dev_l + ql, -0.48 * lb, 0.48 * lb)
            dev_g = np.clip(yr_g[yi] + q_gen_seas * max_dev_g + qg, -0.48 * gb, 0.48 * gb)
            # Center per-year to exact yr_l / yr_g so both 6-year and 2026-only means preserve r_base!
            dev_l -= (np.mean(dev_l) - np.clip(yr_l[yi], -0.20 * lb, 0.20 * lb))
            dev_g -= (np.mean(dev_g) - np.clip(yr_g[yi], -0.20 * gb, 0.20 * gb))
            if yi == ny - 1:
                pass
            for qi in range(4):
                load_q = lb + dev_l[qi]
                gen_q = gb + dev_g[qi]
                flow_rows.append([
                    f"FLW-{zcode}-{int(flow_nums[f_ptr])}",
                    sbus_ids[c], corr_ids[c], zname, int(yr), f"Q{qi + 1}",
                    f"{load_q:.4f}", f"{gen_q:.4f}",
                ])
                f_ptr += 1

    # Exact post-check & zero-mean correction per corridor across all 24 quarters so rounding keeps |r_rec - r_base| < 1e-4
    # Re-center the final Q4 2026 row of each corridor if any tiny clip asymmetry occurred
    for c in range(n_c):
        base_idx = c * 24
        l_vals = [float(flow_rows[base_idx + k][6]) for k in range(24)]
        g_vals = [float(flow_rows[base_idx + k][7]) for k in range(24)]
        dl = 24.0 * float(w2["bus_load_base"][c]) - sum(l_vals)
        dg = 24.0 * float(w2["bus_gen_base"][c]) - sum(g_vals)
        # Spread tiny residual across all 24 quarters evenly
        for k in range(24):
            flow_rows[base_idx + k][6] = f"{l_vals[k] + dl / 24.0:.4f}"
            flow_rows[base_idx + k][7] = f"{g_vals[k] + dg / 24.0:.4f}"

    # Shuffle CSVs and XLSX plan rows
    for lst in (reg_rows, panel_rows, flow_rows, plan_rows):
        perm = rng.permutation(len(lst))
        lst[:] = [lst[int(j)] for j in perm]

    _write_csv(
        os.path.join(target_dir, F["corr_reg"]),
        [
            "corridor_id", "zone", "sending_bus_id", "receiving_bus_id",
            "voltage_kv", "length_km", "thermal_rating_mw", "conductor_age_yr",
        ],
        reg_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["corr_panel"]),
        [
            "panel_record_id", "corridor_id", "zone", "year", "outage_events",
            "forced_outage_mwh", "annual_net_load_shift_pct", "export_date", "record_status",
        ],
        panel_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["bus_flows"]),
        [
            "flow_record_id", "sending_bus_id", "corridor_id", "zone",
            "year", "quarter", "mean_bus_load_mw", "mean_bus_gen_mw",
        ],
        flow_rows,
    )

    # Write grid_transfer_plan_2027.xlsx and normalize via postprocess
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Transfer_Plan_2027"
    ws.append(["corridor_id", "zone", "planned_net_load_shift_2027_pct", "transfer_project_code"])
    for r in plan_rows:
        ws.append(r)
    _style_xlsx_sheet(ws, [18, 15, 30, 22], {3: "0.0000"})
    fn, creator, last_by, created_z, modified_z = WD.CONTAINER_STAMPS["transfer_plan"]
    out_xlsx = os.path.join(target_dir, fn)
    wb.save(out_xlsx)
    postprocess.normalize_ooxml(
        out_xlsx, creator=creator, last_by=last_by,
        created=created_z, modified=modified_z,
        title="2027 Regional Corridor Net-Load Transfer Plan",
        excel=True, company=WD.ORG,
    )


def _build_system3(target_dir, w3):
    """Files 9-12: ffr_contract_register, ffr_monthly_telemetry, active_ffr_roster_2026_12, peak_contingency_hours_2027."""
    rng = np.random.default_rng([WD.SEED, 103])
    n_tot = len(w3["z"])
    n_tel = len(w3["fac_rep"])

    fac_nums = WD.nonconst_id_nums(rng, n_tot + 300, start=60100, step_choices=(1, 2, 3, 5, 7))
    tel_nums = WD.nonconst_id_nums(rng, n_tel + 3000, start=200100, step_choices=(1, 2, 3, 4, 6))

    fac_ids = []
    reg_rows = []
    for i in range(n_tot):
        zi = int(w3["z"][i])
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        fid = f"FFR-{zcode}-{int(fac_nums[i])}"
        fac_ids.append(fid)
        term_m = int(w3["contract_end_m"][i] - w3["enroll_m"][i] + 1)
        reg_rows.append([
            fid, zname, core.S3_SECTORS[int(w3["sec"][i])],
            f"{w3['mw'][i]:.4f}", WD.ym_to_str(w3["enroll_m"][i]),
            term_m, WD.ym_to_str(w3["contract_end_m"][i]),
        ])

    # Active Dec 2026 availability lookup for active_ffr_roster_2026_12.csv
    dec26_mask = w3["cal_rep"] == core.S3_MONTHS_HIST
    dec26_av = {}
    for fi, av in zip(w3["fac_rep"][dec26_mask], w3["avail_obs"][dec26_mask]):
        dec26_av[int(fi)] = float(av)

    roster_rows = []
    r_idx = np.where(w3["roster_mask"])[0]
    for i in r_idx:
        zi = int(w3["z"][i])
        zname = ZONES[zi]
        roster_rows.append([
            fac_ids[int(i)], zname, core.S3_SECTORS[int(w3["sec"][i])],
            f"{w3['mw'][i]:.4f}", WD.ym_to_str(w3["enroll_m"][i]),
            WD.ym_to_str(w3["contract_end_m"][i]), f"{dec26_av[int(i)]:.4f}",
        ])

    # Monthly active settlement telemetry (~215k clean + 3,600 re-export dups + 2,400 TEST_CANCELLED)
    # Build cleanly with vectorized numpy where possible for speed
    ym_strs = [WD.ym_to_str(m) for m in range(1, core.S3_MONTHS_HIST + 1)]
    f_arr = w3["fac_rep"]
    c_arr = w3["cal_rep"]
    av_arr = w3["avail_obs"]
    mw_rep = w3["mw"][f_arr]
    avail_mw_arr = mw_rep * av_arr
    z_rep = w3["z"][f_arr]
    zcodes_by_z = [WD.ZONE_CODES[z] for z in ZONES]

    tel_rows = []
    for k in range(n_tel):
        zi = int(z_rep[k])
        fi = int(f_arr[k])
        av = float(av_arr[k])
        t_stat = "PASS" if av >= 0.72 else "MARGINAL"
        tel_rows.append([
            f"TEL-{zcodes_by_z[zi]}-{int(tel_nums[k])}",
            fac_ids[fi], ZONES[zi], ym_strs[int(c_arr[k]) - 1],
            f"{avail_mw_arr[k]:.4f}", f"{av:.4f}", t_stat, "2027-01-09", "ACTIVE",
        ])

    tdup = rng.choice(n_tel, size=3600, replace=False)
    for di in tdup:
        row = list(tel_rows[int(di)])
        row[7] = "2027-01-03"  # superseded by 2027-01-09
        tel_rows.append(row)

    for k in range(2400):
        zi = int(rng.integers(0, NZ))
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        tel_rows.append([
            f"TEL-{zcode}-{int(tel_nums[n_tel + k])}",
            f"FFR-{zcode}-{int(fac_nums[n_tot + (k % 280)])}",
            zname, ym_strs[int(rng.integers(0, core.S3_MONTHS_HIST))],
            f"{rng.uniform(0.3, 1.8):.4f}", f"{rng.uniform(0.65, 0.95):.4f}",
            "PASS", "2027-01-09", "TEST_CANCELLED",
        ])

    # Peak contingency hours 2027 (12 monthly rows summing to 4.00 h/yr)
    peak_rows = []
    for m27 in range(1, 13):
        peak_rows.append([
            f"2027-{m27:02d}",
            f"{core.S3_PEAK_HRS_2027[m27 - 1]:.2f}",
            WD.SEASON_BANDS_CHILE[m27 - 1],
        ])

    for lst in (reg_rows, roster_rows, tel_rows):
        perm = rng.permutation(len(lst))
        lst[:] = [lst[int(j)] for j in perm]

    _write_csv(
        os.path.join(target_dir, F["ffr_reg"]),
        [
            "facility_id", "zone", "sector", "contracted_mw",
            "enrollment_month", "contract_term_months", "contract_end_month",
        ],
        reg_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["ffr_roster"]),
        [
            "facility_id", "zone", "sector", "contracted_mw",
            "enrollment_month", "contract_end_month", "dec2026_availability_ratio",
        ],
        roster_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["ffr_tel"]),
        [
            "telemetry_id", "facility_id", "zone", "month",
            "available_mw", "availability_ratio", "dispatch_test_status",
            "export_date", "record_status",
        ],
        tel_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["peak_hrs"]),
        ["month", "expected_n1_contingency_hours", "season_band"],
        peak_rows,
    )


def _build_distractors(target_dir):
    """Files 14-16: Three realistic unlabelled operational distractors."""
    rng = np.random.default_rng([WD.SEED, 104])

    # 14. crew_overtime_expenses_2026.xlsx (72 zone-month rows, varied crew counts & overtime)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Crew_Overtime_2026"
    ws.append([
        "month", "zone", "active_line_crews", "regular_hours",
        "overtime_hours", "overtime_cost_usd", "weather_callout_events",
    ])
    base_crews = {"Atacama": 14, "Biobio": 26, "Coquimbo": 13, "Los Lagos": 23, "Maule": 17, "Valparaiso": 29}
    ot_rows = []
    for mo in range(1, 13):
        winter = 1.28 if mo in (6, 7, 8) else (1.12 if mo in (1, 2) else 0.94)
        for z in ZONES:
            crews = base_crews[z] + int(rng.choice([-1, 0, 0, 1, 2]))
            reg_h = crews * int(rng.integers(154, 173))
            ot_h = round(float(crews * rng.uniform(11.5, 24.8) * winter), 1)
            rate = float(rng.uniform(41.5, 52.0))
            cost = round(ot_h * rate, 2)
            calls = int(rng.poisson(max(2.0, crews * 0.42 * winter)))
            ot_rows.append([f"2026-{mo:02d}", z, crews, reg_h, ot_h, cost, calls])
    for r in ot_rows:
        ws.append(r)
    _style_xlsx_sheet(ws, [12, 14, 18, 15, 16, 19, 22], {3: "#,##0", 4: "#,##0", 5: "#,##0.0", 6: "$#,##0.00", 7: "#,##0"})
    fn, creator, last_by, created_z, modified_z = WD.CONTAINER_STAMPS["dist_ot"]
    out_ot = os.path.join(target_dir, fn)
    wb.save(out_ot)
    postprocess.normalize_ooxml(
        out_ot, creator=creator, last_by=last_by,
        created=created_z, modified=modified_z,
        title="2026 Regional Field Crew Overtime Expenses",
        excel=True, company=WD.ORG,
    )

    # 15. transformer_oil_vendor_invoices_2026.csv (~1,380 realistic invoices strictly 2026-01-02..2026-12-31)
    n_inv = 1380
    inv_nums = WD.nonconst_id_nums(rng, n_inv, start=90400, step_choices=(1, 2, 3, 5, 7, 11))
    oil_rows = []
    for k in range(n_inv):
        zi = int(rng.choice(NZ, p=[0.11, 0.22, 0.10, 0.20, 0.13, 0.24]))
        zname = ZONES[zi]
        zcode = WD.ZONE_CODES[zname]
        mo = int(rng.integers(1, 13))
        min_d = 2 if mo == 1 else 1
        dy = int(rng.integers(min_d, WD.month_last_day(2026, mo) + 1))
        grade = str(rng.choice(["IEC-60296-INHIBITED", "IEC-60296-UNINHIBITED", "ESTER-MIDEL-7131"], p=[0.58, 0.27, 0.15]))
        liters = int(rng.choice([208, 416, 624, 1000, 2000, 4000]))
        if grade == "ESTER-MIDEL-7131":
            unit_p = float(rng.uniform(8.20, 9.85))
        elif grade == "IEC-60296-INHIBITED":
            unit_p = float(rng.uniform(3.05, 3.68))
        else:
            unit_p = float(rng.uniform(2.75, 3.32))
        amt = round(liters * unit_p, 2)
        vendor = WD.OIL_VENDORS[int(rng.integers(0, len(WD.OIL_VENDORS)))]
        oil_rows.append([
            f"OIL-{zcode}-{int(inv_nums[k])}", dt.date(2026, mo, dy).strftime("%Y-%m-%d"),
            zname, vendor, grade, liters, f"{amt:.2f}",
        ])
    perm = rng.permutation(len(oil_rows))
    oil_rows = [oil_rows[int(j)] for j in perm]
    _write_csv(
        os.path.join(target_dir, F["dist_oil"]),
        ["invoice_id", "invoice_date", "zone", "vendor_name", "oil_grade", "volume_liters", "invoice_amount_usd"],
        oil_rows,
    )

    # 16. scada_comms_uptime_2026.csv (72 zone-month rows)
    comm_rows = []
    rtu_base = {"Atacama": 84, "Biobio": 132, "Coquimbo": 79, "Los Lagos": 118, "Maule": 96, "Valparaiso": 141}
    for mo in range(1, 13):
        for z in ZONES:
            rtus = rtu_base[z] + int(rng.choice([0, 0, 1, 2]))
            uptime = float(np.clip(rng.normal(99.84, 0.09), 99.31, 99.99))
            lat_ms = float(np.clip(rng.normal(24.5, 4.2), 14.0, 42.0))
            drops = int(rng.poisson(2.6))
            comm_rows.append([
                f"2026-{mo:02d}", z, rtus, f"{uptime:.3f}", f"{lat_ms:.1f}", drops,
            ])
    _write_csv(
        os.path.join(target_dir, F["dist_comms"]),
        ["month", "zone", "monitored_rtu_count", "telemetry_uptime_pct", "median_fiber_latency_ms", "link_failover_events"],
        comm_rows,
    )


def _csv_fallback_map():
    return {
        fn: dt.datetime.fromisoformat(stamp).replace(tzinfo=dt.timezone.utc)
        for fn, stamp in WD.CSV_MTIMES.items()
    }


def build_pack(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    # Remove stale files so rebuild is always clean
    for fn in os.listdir(target_dir):
        fp = os.path.join(target_dir, fn)
        if os.path.isfile(fp):
            os.unlink(fp)

    w1 = core.s1_world()
    w2 = core.s2_world()
    w3 = core.s3_world()

    _build_system1(target_dir, w1)
    _build_system2(target_dir, w2)
    _build_system3(target_dir, w3)
    _build_distractors(target_dir)
    docs.write_rs2027_pdf(target_dir)
    postprocess.own_mtimes(target_dir, fallback=_csv_fallback_map())
    return sorted(os.listdir(target_dir))


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(HERE), "target")
    files = build_pack(tdir)
    print(f"Built {len(files)} files in {tdir}:")
    for fn in files:
        print(f"  {fn:45s} {os.path.getsize(os.path.join(tdir, fn)):>11,} bytes")
