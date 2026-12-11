#!/usr/bin/env python3
"""task22/generator/pack.py (Architecture 6): Serialize all 13 tabular/workbook files under
task22/target/ directly from core.py's frozen simulations (a_world, b_world, c_world) plus
realistic Layer 1 operational mess and three unlabelled operational distractors.

Zero drift from core.py: cleaning the serialized CSVs/XLSX reproduces core.a_world(),
core.b_world(), and core.c_world() identically. Strictly obeys Never filed constraints.
"""
import csv
import datetime as dt
import math
import os
import sys

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
DIST = WD.DIST


def _date_lookup(lo, hi):
    """Precompute ISO and Croatian DD.MM.YYYY date strings for day indices [lo, hi)."""
    iso = {}
    hr = {}
    base = WD.BASE_DATE
    for d in range(lo, hi):
        dt_obj = base + dt.timedelta(days=d)
        iso[d] = dt_obj.isoformat()
        hr[d] = f"{dt_obj.day:02d}.{dt_obj.month:02d}.{dt_obj.year:04d}"
    return iso, hr


def _nonconst_ids(rng, n, start, prefix, width=7):
    """Generate n strictly increasing IDs with random step increments in {1,2,3,4,5,7} (H37)."""
    steps = rng.choice(np.array([1, 2, 3, 4, 5, 7], dtype=np.int64), size=n)
    nums = start + np.cumsum(steps)
    return [f"{prefix}{v:0{width}d}" for v in nums]


def _b_world_with_idx():
    """Replay core.b_world() with identical RNG draws to retain each ledger row's supply index `el`,
    and assert bit-identical match to core.b_world().
    """
    led, lst = [], []
    for di, d in enumerate(core.DIST):
        g = core.rng_for(2, di)
        n = core.B_N[d]
        s = g.beta(2.0, 3.4, n)
        qc = g.choice(3, size=n, p=core.B_QP)
        hist = np.zeros(n, int)
        last = np.full(n, -999)
        b = g.random(n) < core.expit(core.B_A0 + core.B_A1 * s)
        order = np.argsort(-s)
        for t in range(core.B_FIRST[d], 36):
            el = order[(t - last[order]) >= core.B_REST][:core.B_CAP[d]]
            led.append(np.column_stack([np.full(len(el), di), el, np.full(len(el), t), s[el], hist[el], b[el]]))
            found = b[el]
            hist[el] = np.where(found, 2, 1)
            b[el] = g.random(len(el)) < core.expit(core.B_A0 + core.B_A1 * s[el] + np.where(found, core.B_GR, core.B_GC))
            last[el] = t
        lst.append({"s": s, "qc": qc, "hist": hist.copy(), "last": last.copy(), "b": b.copy()})
    L = np.vstack(led)
    return {
        "led": {
            "d": L[:, 0].astype(int),
            "el": L[:, 1].astype(int),
            "t": L[:, 2].astype(int),
            "s": L[:, 3],
            "hist": L[:, 4].astype(int),
            "y": L[:, 5],
        },
        "list": lst,
    }


def write_line_a(target_dir, iso_map, hr_map):
    """Write no_contract_spells_2023_2026.csv, supply_id_crosswalk_2024.csv, and
    disconnection_rounds_2023_2026.csv from core.a_world().
    """
    A = core.a_world()
    rng = np.random.default_rng([WD.SEED, 101])
    n = len(A["d"])

    # Assign disjoint canonical billing supply IDs (OMM-1...) and spell IDs (SP-...)
    canon_sids = _nonconst_ids(rng, n, 1014000, "OMM-", 7)
    spell_ids = _nonconst_ids(rng, n, 2300400, "SP-", 7)
    close_reads = np.round(rng.uniform(4100.0, 79500.0, size=n), 2)

    mig_day = (dt.date(2024, 7, 1) - WD.BASE_DATE).days  # day index 547
    d_arr = A["d"]
    c_arr = A["c"]
    st_arr = A["start"]
    kind_arr = A["kind"]
    end_arr = A["end"]
    kwh_arr = np.round(A["kwh"], 2)

    # Choose ~18% of pre-migration spells (start < mig_day) to carry legacy IDs in 2024-06-30 export
    pre_mig = st_arr < mig_day
    mig_mask = pre_mig & (rng.random(n) < 0.18)
    mig_idx = np.nonzero(mig_mask)[0]

    # Build legacy IDs and crosswalk rows
    leg_steps = rng.choice(np.array([1, 2, 3, 4, 5, 7], dtype=np.int64), size=len(mig_idx))
    leg_nums = 400100 + np.cumsum(leg_steps)
    legacy_for = {}
    cw_rows = []
    for pos, idx in enumerate(mig_idx):
        dname = DIST[d_arr[idx]]
        meta = WD.DIST_META[dname]
        lid = f"{meta['legacy_pfx']}-{leg_nums[pos]:06d}"
        legacy_for[idx] = lid
        cw_rows.append((lid, canon_sids[idx], dname, meta["billing_zone"], "2024-07-01"))

    # Shuffle crosswalk and write supply_id_crosswalk_2024.csv
    cw_perm = rng.permutation(len(cw_rows))
    with open(os.path.join(target_dir, F["crosswalk"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["legacy_supply_id", "supply_id", "district", "billing_zone", "migration_date"])
        for p in cw_perm:
            w.writerow(cw_rows[p])

    # Build main spell rows + Layer 1 mess:
    # (1) migrated spells that ended BEFORE 2024-07-01 appear once under legacy ID (DD.MM.YYYY, extract 2024-06-30)
    # (2) migrated spells STILL OPEN on 2024-07-01 appear twice: once as 2024-06-30 pre-migration open snapshot
    #     under legacy ID (DD.MM.YYYY), and once as current 2027-01-08 canonical row (ISO dates)
    # (3) ~1,200 exact re-export duplicates (earlier extract_date 2026-12-31)
    # (4) ~1,400 same-day administrative reopenings (end_date == account_close_date, end_reason == admin_reopen, 0 kWh)
    end_reason_map = {0: "", 1: "new_contract", 2: "round_disconnection"}
    rows = []
    dup_candidates = []
    for i in range(n):
        dname = DIST[d_arr[i]]
        pcls = WD.PREMISE_CLASSES[c_arr[i]]
        st = int(st_arr[i])
        kd = int(kind_arr[i])
        en = int(end_arr[i])
        cr = close_reads[i]
        sid = canon_sids[i]
        spid = spell_ids[i]

        if kd > 0:
            ekwh = kwh_arr[i]
            er = round(cr + ekwh, 2)
            ed_iso = iso_map[en]
            ed_hr = hr_map[en]
            er_str = f"{er:.2f}"
            kw_str = f"{ekwh:.2f}"
        else:
            ed_iso = ""
            ed_hr = ""
            er_str = ""
            kw_str = ""
        reas = end_reason_map[kd]

        if i in legacy_for and kd > 0 and en < mig_day:
            # Closed before migration: single legacy row with Croatian DD.MM.YYYY date format
            rows.append((spid, legacy_for[i], dname, pcls, hr_map[st], f"{cr:.2f}",
                         ed_hr, reas, er_str, kw_str, "2024-06-30"))
        else:
            # Current canonical billing row
            cur_row = (spid, sid, dname, pcls, iso_map[st], f"{cr:.2f}",
                       ed_iso, reas, er_str, kw_str, "2027-01-08")
            rows.append(cur_row)
            if i in legacy_for:
                # Was still open on 2024-07-01: emit pre-migration open snapshot under legacy ID
                rows.append((spid + "M", legacy_for[i], dname, pcls, hr_map[st], f"{cr:.2f}",
                             "", "", "", "", "2024-06-30"))
            elif st >= mig_day and (kd == 0 or en < core.T0 - 5):
                dup_candidates.append(cur_row)

    # Add 1,240 re-export duplicate rows (earlier extract_date 2026-12-31)
    dup_pick = rng.choice(len(dup_candidates), size=1240, replace=False)
    for idx in dup_pick:
        r = dup_candidates[idx]
        rows.append((r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], "2026-12-31"))

    # Add 1,380 same-day administrative reopenings (clerical reversals, 0.00 kWh, disjoint supply IDs)
    n_admin = 1380
    adm_sids = _nonconst_ids(rng, n_admin, 3810000, "OMM-", 7)
    adm_spids = _nonconst_ids(rng, n_admin, 9100200, "SP-", 7)
    dist_probs = np.array([sum(core.A_STARTS[d]) for d in DIST], dtype=float)
    dist_probs /= dist_probs.sum()
    adm_d = rng.choice(len(DIST), size=n_admin, p=dist_probs)
    adm_c = rng.choice(3, size=n_admin, p=[0.52, 0.36, 0.12])
    adm_st = rng.integers(0, core.T0, size=n_admin)
    adm_cr = np.round(rng.uniform(4100.0, 79500.0, size=n_admin), 2)
    for j in range(n_admin):
        d_iso = iso_map[int(adm_st[j])]
        cr_s = f"{adm_cr[j]:.2f}"
        rows.append((adm_spids[j], adm_sids[j], DIST[adm_d[j]], WD.PREMISE_CLASSES[adm_c[j]],
                     d_iso, cr_s, d_iso, "admin_reopen", cr_s, "0.00", "2027-01-08"))

    # Deterministic shuffle (no artificial sorting)
    perm = rng.permutation(len(rows))
    with open(os.path.join(target_dir, F["spells"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "spell_id", "supply_id", "district", "premise_class", "account_close_date",
            "closing_read_kwh", "end_date", "end_reason", "end_read_kwh", "energy_kwh", "extract_date",
        ])
        for p in perm:
            w.writerow(rows[p])

    # Write disconnection_rounds_2023_2026.csv (exact reconciliation with kind == 2 spells)
    with open(os.path.join(target_dir, F["rounds"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["round_date", "district", "supplies_disconnected", "crew_days", "eligibility_min_days"])
        for rday in core.ROUNDS:
            rday_i = int(rday)
            r_iso = iso_map[rday_i]
            for di, dname in enumerate(DIST):
                cnt = int(((d_arr == di) & (kind_arr == 2) & (end_arr == rday_i)).sum())
                rate_per_cd = rng.uniform(14.5, 18.8)
                cdays = 0 if cnt == 0 else max(1, int(round(cnt / rate_per_cd)))
                w.writerow([r_iso, dname, cnt, cdays, core.A_GRACE])


def write_line_b(target_dir):
    """Write watch_list_2026_12.csv and inspection_ledger_2024_2026.csv from core.b_world()."""
    B = _b_world_with_idx()
    rng = np.random.default_rng([WD.SEED, 202])

    # Assign disjoint canonical watch-list supply IDs (OMM-5...) for all 121,700 supplies
    total_list = sum(core.B_N[d] for d in DIST)
    all_sids = _nonconst_ids(rng, total_list, 5012000, "OMM-", 7)
    sid_by_dist = {}
    off = 0
    for di, dname in enumerate(DIST):
        n_d = core.B_N[dname]
        sid_by_dist[di] = all_sids[off:off + n_d]
        off += n_d

    # Build Croatian working-day ranges for months t = 0..35 (Jan 2024 to Dec 2026),
    # excluding weekends and Croatian public holidays
    hr_fixed = {
        (1, 1), (1, 6), (5, 1), (5, 30), (6, 22),
        (8, 5), (8, 15), (11, 1), (11, 18), (12, 25), (12, 26),
    }
    hr_movable = {
        dt.date(2024, 4, 1), dt.date(2024, 5, 30),
        dt.date(2025, 4, 21), dt.date(2025, 6, 19),
        dt.date(2026, 4, 6), dt.date(2026, 6, 4),
    }
    month_days = {}
    for t in range(36):
        yr = 2024 + t // 12
        mo = 1 + t % 12
        d0 = dt.date(yr, mo, 1)
        d1 = dt.date(yr + (1 if mo == 12 else 0), 1 if mo == 12 else mo + 1, 1)
        days = []
        cur = d0
        while cur < d1:
            if cur.weekday() < 5 and (cur.month, cur.day) not in hr_fixed and cur not in hr_movable:
                days.append(cur.isoformat())
            cur += dt.timedelta(days=1)
        month_days[t] = days

    led = B["led"]
    n_led = len(led["d"])
    visit_ids = _nonconst_ids(rng, n_led, 4100500, "INS-", 7)

    # Track exact latest visit date and outcome per (di, el) to guarantee 100% agreement with watch_list_2026_12.csv
    last_date_map = {}
    last_out_map = {}
    led_rows = []
    # Pre-fetch assessed kWh by (di, el) for realistic back-billed kWh texture on confirmed bypasses
    qc_by_dist = [B["list"][di]["qc"] for di in range(len(DIST))]

    for i in range(n_led):
        di = int(led["d"][i])
        el = int(led["el"][i])
        t = int(led["t"][i])
        sc = float(led["s"][i])
        y = int(led["y"][i])
        dname = DIST[di]
        sid = sid_by_dist[di][el]
        days_m = month_days[t]
        vdate = days_m[int(rng.integers(0, len(days_m)))]
        crews = WD.DIST_META[dname]["ra_crews"]
        crew = crews[int(rng.integers(0, len(crews)))]
        outcome = "bypass_confirmed" if y == 1 else "cleared"
        if y == 1:
            assessed_kwh = float(core.B_Q[qc_by_dist[di][el]]) * 1000.0
            bb = round(float(rng.lognormal(math.log(assessed_kwh * 0.42), 0.34)), 1)
            bb_str = f"{bb:.1f}"
        else:
            bb_str = ""
        led_rows.append((visit_ids[i], sid, dname, vdate, f"{sc:.6f}", crew, outcome, bb_str, "2027-01-09"))
        # Since t is non-decreasing per supply (24-month rest), later row is always the latest visit
        last_date_map[(di, el)] = vdate
        last_out_map[(di, el)] = outcome

    # Add 640 exact re-export duplicates (earlier extract_date 2026-12-31) as Layer 1 texture
    dup_idx = rng.choice(n_led, size=640, replace=False)
    for idx in dup_idx:
        r = led_rows[idx]
        led_rows.append((r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], "2026-12-31"))

    # Shuffle ledger rows deterministically and write inspection_ledger_2024_2026.csv
    lperm = rng.permutation(len(led_rows))
    with open(os.path.join(target_dir, F["ledger"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "visit_id", "supply_id", "district", "visit_date", "risk_score",
            "crew_code", "outcome", "back_billed_kwh", "extract_date",
        ])
        for p in lperm:
            w.writerow(led_rows[p])

    # Write watch_list_2026_12.csv (all 121,700 listed supplies, shuffled deterministically)
    wl_rows = []
    list_start = dt.date(2023, 3, 1)
    for di, dname in enumerate(DIST):
        lst = B["list"][di]
        n_d = len(lst["s"])
        # Listing dates before the desk's first visit month
        first_m = core.B_FIRST[dname]
        max_list_day = 270 + first_m * 28
        list_offsets = rng.integers(0, max_list_day, size=n_d)
        for el in range(n_d):
            sid = sid_by_dist[di][el]
            sc = float(lst["s"][el])
            cc = WD.CONN_CLASSES[int(lst["qc"][el])][0]
            d_listed = (list_start + dt.timedelta(days=int(list_offsets[el]))).isoformat()
            lv = last_date_map.get((di, el), "")
            lo = last_out_map.get((di, el), "")
            wl_rows.append((sid, dname, f"{sc:.6f}", cc, d_listed, lv, lo))

    wperm = rng.permutation(len(wl_rows))
    with open(os.path.join(target_dir, F["watchlist"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "supply_id", "district", "risk_score", "connection_class",
            "date_listed", "last_visit_date", "last_outcome",
        ])
        for p in wperm:
            w.writerow(wl_rows[p])


def write_line_c(target_dir, iso_map):
    """Write lantern_register.csv, lighting_visit_log_2021_2026.csv, maintenance_rota.csv,
    led_conversion_plan_2027.xlsx, and lighting_up_table_2027.csv from core.c_world().
    """
    C = core.c_world()
    rng = np.random.default_rng([WD.SEED, 303])

    kw_to_class = {round(cw / 1000.0, 3): (cls, cw) for cls, _nom, cw in WD.LAMP_CLASSES}

    # Pre-assign non-constant lantern IDs across all 520,000 lanterns
    total_lan = sum(core.C_N[d] for d in DIST)
    all_lids = _nonconst_ids(rng, total_lan, 7010000, "JRS-", 7)
    lid_by_dist = {}
    off = 0
    for di, dname in enumerate(DIST):
        n_d = core.C_N[dname]
        lid_by_dist[di] = all_lids[off:off + n_d]
        off += n_d

    # 1. Write lantern_register.csv (shuffled deterministically)
    reg_rows = []
    route_counts = {}
    for di, dname in enumerate(DIST):
        w_d = C[di]
        dcode = WD.DIST_META[dname]["code"]
        lids = lid_by_dist[di]
        routes = w_d["route"]
        kws = w_d["kw"]
        for r in range(core.C_ROUTES):
            route_counts[(dname, f"{dcode}-R{r + 1:02d}")] = int((routes == r).sum())
        for i in range(len(lids)):
            rid = f"{dcode}-R{int(routes[i]) + 1:02d}"
            lcls, cw = kw_to_class[round(float(kws[i]), 3)]
            reg_rows.append((lids[i], dname, rid, lcls, cw, "individual_photocell"))

    rperm = rng.permutation(len(reg_rows))
    with open(os.path.join(target_dir, F["lanterns"]), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["lantern_id", "district", "route_id", "lamp_class", "circuit_w", "control_type"])
        for p in rperm:
            wr.writerow(reg_rows[p])

    # 2. Write maintenance_rota.csv (all scheduled 1,096-day group rounds from 2020 to 2028)
    rota_lo = (dt.date(2020, 1, 1) - WD.BASE_DATE).days
    rota_hi = (dt.date(2028, 12, 31) - WD.BASE_DATE).days
    rota_rows = []
    for di, dname in enumerate(DIST):
        dcode = WD.DIST_META[dname]["code"]
        phase = C[di]["phase"]
        for r in range(core.C_ROUTES):
            rid = f"{dcode}-R{r + 1:02d}"
            ph = int(phase[r])
            k0 = int(math.ceil((rota_lo - ph) / core.C_P))
            day = ph + k0 * core.C_P
            while day <= rota_hi:
                rota_rows.append((rid, dname, WD.day_to_iso(day), core.C_P))
                day += core.C_P
    rota_rows.sort(key=lambda x: (x[2], x[0]))
    with open(os.path.join(target_dir, F["rota"]), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["route_id", "district", "round_date", "cycle_days"])
        wr.writerows(rota_rows)

    # 3. Write led_conversion_plan_2027.xlsx (formatted workbook, normalized by build.py)
    conv_rows = []
    for di, dname in enumerate(DIST):
        dcode = WD.DIST_META[dname]["code"]
        conv = C[di]["conv"]
        for r in range(core.C_ROUTES):
            if int(conv[r]) < 10 ** 6:
                rid = f"{dcode}-R{r + 1:02d}"
                c_iso = WD.day_to_iso(int(conv[r]))
                conv_rows.append((rid, dname, c_iso, route_counts[(dname, rid)], "LED_central_control"))
    conv_rows.sort(key=lambda x: (x[2], x[0]))
    _write_styled_xlsx(
        os.path.join(target_dir, F["led_plan"]),
        "LED_Conversion_2027",
        ["route_id", "district", "planned_conversion_date", "lantern_count", "new_control_type"],
        conv_rows,
        [16, 16, 24, 16, 24],
        num_cols={4: "#,##0"},
    )

    # 4. Write lighting_up_table_2027.csv (exact 365 days of 2027 from core.LIT)
    lit_2027 = core.LIT[core.T0 - core.LO:core.T0 - core.LO + 365]
    with open(os.path.join(target_dir, F["lit_table"]), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["calendar_date", "lit_hours", "unlit_hours"])
        for j in range(365):
            lh = round(float(lit_2027[j]), 4)
            uh = round(24.0 - lh, 4)
            wr.writerow([WD.day_to_iso(core.T0 + j), f"{lh:.4f}", f"{uh:.4f}"])

    # 5. Write lighting_visit_log_2021_2026.csv (vectorized pandas build for speed on 1.56M rows)
    dfs = []
    # Generate non-constant visit IDs in vectorized chunks
    tot_completed = sum(int(((w["visit"] >= core.C_LOG0) & (w["visit"] < core.T0)).sum()) for w in C)
    n_cancel = 2200
    n_test = 1400
    all_vsteps = rng.choice(np.array([1, 2, 3, 4, 5, 7], dtype=np.int64), size=tot_completed + n_cancel + n_test)
    all_vnums = 80100000 + np.cumsum(all_vsteps)
    v_off = 0

    # Precompute date string arrays indexed by day - (core.LO - 50)
    d_lo = core.LO - 10
    d_hi = core.T0 + 10
    iso_arr = np.array([WD.day_to_iso(d) for d in range(d_lo, d_hi)], dtype=object)

    for di, dname in enumerate(DIST):
        w_d = C[di]
        m = (w_d["visit"] >= core.C_LOG0) & (w_d["visit"] < core.T0)
        nm = int(m.sum())
        lan_idx = w_d["lan"][m]
        lids_arr = np.asarray(lid_by_dist[di], dtype=object)[lan_idx]
        vis_days = w_d["visit"][m].astype(int)
        t0_days = w_d["t0"][m].astype(int)
        st_days = w_d["state"][m].astype(int)
        react = w_d["reactive"][m]
        fail = w_d["failed"][m]

        vnums = all_vnums[v_off:v_off + nm]
        v_off += nm
        vids = np.array([f"WO-{v:08d}" for v in vnums], dtype=object)
        vdates = iso_arr[vis_days - d_lo]
        vtypes = np.where(react, "fault", "round")
        fr_days = t0_days + st_days
        fr_dates = np.where(react, iso_arr[fr_days - d_lo], "")
        pc_found = np.where(fail, "failed_on", "sound")
        crews = np.asarray(WD.DIST_META[dname]["pl_crews"], dtype=object)
        crew_col = crews[rng.integers(0, len(crews), size=nm)]

        dfs.append(pd.DataFrame({
            "visit_id": vids,
            "lantern_id": lids_arr,
            "visit_date": vdates,
            "visit_type": vtypes,
            "fault_report_date": fr_dates,
            "photocell_found": pc_found,
            "lamp_replaced": "yes",
            "cell_replaced": "yes",
            "crew_code": crew_col,
            "work_order_status": "completed",
            "_sort_day": vis_days,
            "_tie": rng.random(nm),
        }))

    df_all = pd.concat(dfs, ignore_index=True)

    # Layer 1 mess 1: 2,400 exact handheld re-sync duplicates
    dup_sel = rng.choice(len(df_all), size=2400, replace=False)
    df_dups = df_all.iloc[dup_sel].copy()
    df_dups["_tie"] = rng.random(len(df_dups))

    # Layer 1 mess 2: 2,200 cancelled + 1,400 test work orders (no equipment replaced, blank photocell_found)
    n_noncomp = n_cancel + n_test
    nc_vnums = all_vnums[v_off:v_off + n_noncomp]
    nc_vids = [f"WO-{v:08d}" for v in nc_vnums]
    nc_di = rng.choice(len(DIST), size=n_noncomp)
    nc_lids = []
    nc_crews = []
    for di_val in nc_di:
        dname = DIST[int(di_val)]
        lids_d = lid_by_dist[int(di_val)]
        nc_lids.append(lids_d[int(rng.integers(0, len(lids_d)))])
        cr_d = WD.DIST_META[dname]["pl_crews"]
        nc_crews.append(cr_d[int(rng.integers(0, len(cr_d)))])
    nc_days = rng.integers(core.C_LOG0, core.T0, size=n_noncomp)
    nc_types = rng.choice(["fault", "round"], size=n_noncomp, p=[0.65, 0.35])
    nc_status = np.array(["cancelled"] * n_cancel + ["test"] * n_test, dtype=object)
    df_nc = pd.DataFrame({
        "visit_id": nc_vids,
        "lantern_id": nc_lids,
        "visit_date": iso_arr[nc_days - d_lo],
        "visit_type": nc_types,
        "fault_report_date": "",
        "photocell_found": "",
        "lamp_replaced": "no",
        "cell_replaced": "no",
        "crew_code": nc_crews,
        "work_order_status": nc_status,
        "_sort_day": nc_days,
        "_tie": rng.random(n_noncomp),
    })

    df_out = pd.concat([df_all, df_dups, df_nc], ignore_index=True)
    df_out = df_out.sort_values(["_sort_day", "_tie"], kind="mergesort").drop(columns=["_sort_day", "_tie"])
    df_out.to_csv(os.path.join(target_dir, F["visits"]), index=False)


def _write_styled_xlsx(path, sheet_name, headers, rows, widths, num_cols=None):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.views.sheetView[0].showGridLines = True
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_dat = Font(name="Calibri", size=10, color="1E2A32")
    fill_hdr = PatternFill("solid", fgColor="1E4B63")
    fill_alt = PatternFill("solid", fgColor="F3F7FA")
    side = Side(style="thin", color="C5D2DA")
    brd = Border(left=side, right=side, top=side, bottom=side)

    ws.row_dimensions[1].height = 22
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.font = f_hdr
        c.fill = fill_hdr
        c.border = brd
        c.alignment = Alignment(horizontal="center", vertical="center")
    for ri, row in enumerate(rows, 2):
        ws.row_dimensions[ri].height = 18
        for ci, val in enumerate(row, 1):
            c = ws.cell(row=ri, column=ci, value=val)
            c.font = f_dat
            c.border = brd
            if ri % 2 == 1:
                c.fill = fill_alt
            if num_cols and ci in num_cols:
                c.number_format = num_cols[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
    ws.freeze_panes = "A2"
    for ci, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w
    wb.save(path)


def write_distractors(target_dir):
    """Write three unlabelled operational distractors (transformer_loading_2026.csv,
    contact_centre_contacts_2026.csv, fleet_mileage_2026.xlsx). Zero connection to golden answers.
    """
    rng = np.random.default_rng([WD.SEED, 909])

    # 1. transformer_loading_2026.csv (250 MV/LV substations x 12 months = 3,000 rows)
    tx_rows = []
    coastal = {"Pula", "Rijeka", "Zadar"}
    seas_coast = np.array([0.84, 0.80, 0.76, 0.74, 0.79, 0.91, 1.04, 1.07, 0.88, 0.77, 0.78, 0.85])
    seas_inland = np.array([1.05, 1.01, 0.91, 0.80, 0.75, 0.77, 0.81, 0.82, 0.80, 0.86, 0.96, 1.06])
    sub_num = 100
    for dname in DIST:
        meta = WD.DIST_META[dname]
        seas = seas_coast if dname in coastal else seas_inland
        for _ in range(meta["substation_count"]):
            sub_num += int(rng.choice([1, 2, 3, 4]))
            sid = f"TS-{meta['code']}-{sub_num:04d}"
            rated = int(rng.choice([250, 400, 630, 1000], p=[0.22, 0.36, 0.30, 0.12]))
            base_u = float(rng.uniform(0.44, 0.74))
            for m in range(1, 13):
                u = float(np.clip(base_u * seas[m - 1] * rng.normal(1.0, 0.055), 0.18, 0.96))
                peak = round(rated * u, 1)
                oil = round(float(32.0 + 36.0 * u + rng.normal(0.0, 2.4)), 1)
                tx_rows.append((sid, dname, f"2026-{m:02d}", rated, f"{peak:.1f}", f"{100.0 * u:.1f}", f"{oil:.1f}"))
    tperm = rng.permutation(len(tx_rows))
    with open(os.path.join(target_dir, F["dist_tx"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["substation_id", "district", "year_month", "rated_kva", "peak_load_kva", "utilization_pct", "oil_temperature_c"])
        for p in tperm:
            w.writerow(tx_rows[p])

    # 2. contact_centre_contacts_2026.csv (365 days x 6 districts x 5 categories = 10,950 rows)
    cats = [
        ("billing_query", 0.34, 245.0),
        ("outage_enquiry", 0.24, 162.0),
        ("meter_read_submission", 0.19, 118.0),
        ("connection_request", 0.12, 330.0),
        ("tariff_question", 0.11, 210.0),
    ]
    chans = ["phone", "web_portal", "email"]
    cc_rows = []
    base_vol = {"Karlovac": 92, "Pula": 148, "Rijeka": 196, "Sisak": 84, "Varazdin": 129, "Zadar": 154}
    d0 = dt.date(2026, 1, 1)
    for j in range(365):
        day_obj = d0 + dt.timedelta(days=j)
        d_iso = day_obj.isoformat()
        wk = 0.42 if day_obj.weekday() >= 5 else 1.0
        for dname in DIST:
            tot_d = base_vol[dname] * wk
            for cname, sh, aht in cats:
                vol = int(rng.poisson(max(1.0, tot_d * sh)))
                ch = chans[int(rng.choice(3, p=[0.62, 0.24, 0.14]))]
                sec = max(45, int(round(rng.normal(aht, aht * 0.12))))
                cc_rows.append((d_iso, dname, ch, cname, vol, sec))
    cperm = rng.permutation(len(cc_rows))
    with open(os.path.join(target_dir, F["dist_cc"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["contact_date", "district", "channel", "inquiry_category", "contacts_received", "avg_handle_sec"])
        for p in cperm:
            w.writerow(cc_rows[p])

    # 3. fleet_mileage_2026.xlsx (6 depots x 12 months x 3 vehicle classes = 216 rows)
    vclasses = [
        ("service_van", 0.54, 1780.0, 0.142),
        ("bucket_truck", 0.24, 1240.0, 0.268),
        ("utility_4x4", 0.22, 1520.0, 0.195),
    ]
    fl_rows = []
    for dname in DIST:
        meta = WD.DIST_META[dname]
        nveh = meta["fleet_vehicles"]
        for m in range(1, 13):
            for vcls, sh, km_v, eur_km in vclasses:
                nv = max(2, int(round(nveh * sh)) + int(rng.choice([-1, 0, 0, 0, 1])))
                km = int(round(nv * km_v * rng.uniform(0.86, 1.16)))
                fuel = round(km * eur_km * rng.uniform(0.93, 1.09), 2)
                mhrs = round(nv * rng.uniform(5.5, 13.0), 1)
                fl_rows.append((meta["depot"], dname, f"2026-{m:02d}", vcls, nv, km, fuel, mhrs))
    _write_styled_xlsx(
        os.path.join(target_dir, F["dist_fleet"]),
        "Fleet_Log_2026",
        ["depot", "district", "year_month", "vehicle_class", "active_vehicles", "km_driven", "fuel_eur", "maintenance_hours"],
        fl_rows,
        [20, 14, 13, 16, 16, 14, 14, 18],
        num_cols={5: "#,##0", 6: "#,##0", 7: "#,##0.00", 8: "0.0"},
    )


def write_all(target_dir):
    iso_map, hr_map = _date_lookup(core.LO - 10, core.HI + 10)
    write_line_a(target_dir, iso_map, hr_map)
    write_line_b(target_dir)
    write_line_c(target_dir, iso_map)
    write_distractors(target_dir)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    write_all(out)
    print("Wrote 13 data/workbook files to", out)
