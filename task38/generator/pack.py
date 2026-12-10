#!/usr/bin/env python3
"""task38/generator/pack.py: Deterministically cut all CSV, XLSX, and PY input files
under task38/target/ directly from core.py's frozen seed-3801 simulation.

Zero drift from core.py, zero dates past 2026-12-31 in empirical archives, realistic
Layer-1 operational mess (including the 600-line clearing ETL script, Q4 S3 landing
audit log, optimization-day a1-b5 dwell-buffer shard, and out-of-scope b7/b8 + retail
card/ATM distractors).
"""
import csv
import datetime as dt
import hashlib
import math
import os
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core          # noqa: E402
import etl_template  # noqa: E402
import world as WD   # noqa: E402

F = WD.FILES
HUBS = WD.HUBS


def _fmt_date(d, rng, legacy_chance=0.65):
    """Mix Danish DD-MM-YYYY and ISO YYYY-MM-DD for pre-2025 rows; clean ISO from 2025 onward."""
    if d.year < 2025 and rng.random() < legacy_chance:
        return d.strftime("%d-%m-%Y")
    return d.isoformat()


def _hub_out(hub, d):
    """Pre-2025 extracts carry legacy regional codes; 2025+ carry canonical codes."""
    if d.year < 2025:
        return WD.HUB_META[hub]["legacy"]
    return hub


def _add_business_days(start_date, n_bdays):
    """Add n_bdays (Mon-Fri) to start_date, returning a date <= 2026-12-31."""
    cur = start_date
    added = 0
    target = max(1, int(n_bdays))
    cap = dt.date(2026, 12, 31)
    while added < target and cur < cap:
        cur += dt.timedelta(days=1)
        if cur.weekday() < 5:
            added += 1
    return cur


def _business_days_in_range(start_d, end_d):
    out = []
    cur = start_d
    while cur <= end_d:
        if cur.weekday() < 5:
            out.append(cur)
        cur += dt.timedelta(days=1)
    return out


def _hex_tag(rng, prefix, idx_salt):
    raw = f"{prefix}-{idx_salt}-{int(rng.integers(100000, 99999999))}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:8].upper()


def _write_csv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _sha_prefix(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()[:12]


def _build_step1_and_etl_files(target_dir, d1, rng_pack):
    """Generate tm_structuring_alerts_2024_2026.csv, fiu_correspondent_inquiries_2024_2026.csv,
    clearing_ops_calendar_2024_2026.csv, clearing_drop_{a1,b5,b7,b8}_20261218.csv,
    s3_landing_audit_log_2026q4.csv, and clearing_etl_ingest_pipeline.py.
    """
    dates, fz_flags = WD.build_hist_dates()
    # Build mapping from core's 915 normal indices and 180 freeze indices onto real calendar dates.
    # Leap day 2024-02-29 is generated from the exact same normal S1_PARAMS distribution.
    core_fz = d1[HUBS[0]]["is_freeze"]
    core_norm_idx = [i for i in range(len(core_fz)) if core_fz[i] == 0]
    core_fz_idx = [i for i in range(len(core_fz)) if core_fz[i] == 1]

    cal_norm_dates = [d for d, f in zip(dates, fz_flags) if not f]
    cal_fz_dates = [d for d, f in zip(dates, fz_flags) if f]
    assert len(cal_fz_dates) == len(core_fz_idx) == 180
    assert len(cal_norm_dates) == len(core_norm_idx) + 1  # leap day 2024-02-29

    leap_day = dt.date(2024, 2, 29)
    non_leap_norm_dates = [d for d in cal_norm_dates if d != leap_day]
    assert len(non_leap_norm_dates) == len(core_norm_idx) == 915

    # Map every calendar date -> core index (or None for leap day 2024-02-29)
    date_to_core_idx = {}
    for d, ci in zip(non_leap_norm_dates, core_norm_idx):
        date_to_core_idx[d] = ci
    for d, ci in zip(cal_fz_dates, core_fz_idx):
        date_to_core_idx[d] = ci
    date_to_core_idx[leap_day] = None

    typologies = [
        "SPLIT_SUB100K_CORRIDOR",
        "ROUND_TRIP_SMURF_CHAIN",
        "MULTI_ORIGINATOR_FAN_IN",
        "PASS_THROUGH_FX_LAYERING",
    ]
    correspondent_banks = [
        "DEUTDEFFXXX", "NDEASESSXXX", "HANDSESSXXX", "DNBANOKKXXX",
        "INGBNL2AXXX", "COBADEFFXXX", "RABONL2UXXX", "ESSESESSXXX",
    ]

    tm_rows_all = []
    fiu_rows_all = []
    opt_day_confirmed_tm = []
    opt_day_benign_tm = []

    ep_counter = 10041
    for h in HUBS:
        p = core.S1_PARAMS[h]
        dh = d1[h]
        # Gather daily counts (n11, n10, n01) for all 1,096 dates
        day_triples = []
        for d in dates:
            ci = date_to_core_idx[d]
            if ci is not None:
                c11, c10, c01 = int(dh["n11"][ci]), int(dh["n10"][ci]), int(dh["n01"][ci])
            else:
                # 2024-02-29 leap day draw at exact normal parameters
                nt = int(rng_pack.poisson(p["lam0"]))
                p11 = core.P_A_NORM * core.P_B_NORM
                p10 = core.P_A_NORM * (1.0 - core.P_B_NORM)
                p01 = (1.0 - core.P_A_NORM) * core.P_B_NORM
                c11 = int(rng_pack.binomial(nt, p11))
                r1 = nt - c11
                c10 = int(rng_pack.binomial(r1, min(1.0, p10 / max(1.0 - p11, 1e-12))))
                r2 = r1 - c10
                c01 = int(rng_pack.binomial(r2, min(1.0, p01 / max(1.0 - p11 - p10, 1e-12))))
            day_triples.append((d, c11, c10, c01))

        n_obs_h = sum(c11 + c10 + c01 for _, c11, c10, c01 in day_triples)
        # Draw episode values and calibrate mean exactly to core.py's d1[h]["mean_val_m"]
        sigma_ln = 0.25
        raw_vals = rng_pack.lognormal(math.log(p["val_m"]) - 0.5 * sigma_ln**2, sigma_ln, size=n_obs_h)
        raw_vals = raw_vals * (dh["mean_val_m"] / float(raw_vals.mean()))
        val_dkk_arr = np.round(raw_vals * 1_000_000.0, 2)
        v_pos = 0

        for d, c11, c10, c01 in day_triples:
            is_opt = (d == WD.OPTIMIZATION_DAY)
            batch_id = f"KPR-TM-{d.strftime('%Y%m%d')}-01"
            fiu_batch = f"FIU-S26-{d.strftime('%Y%m%d')}-01"

            def _make_ep_ref():
                nonlocal ep_counter
                ep_counter += int(rng_pack.integers(1, 9))
                return f"STR-{d.strftime('%y%m%d')}-{_hex_tag(rng_pack, h, ep_counter)}"

            # 1) Detected by BOTH TM (Channel A) and FIU/Correspondent (Channel B)
            for _ in range(c11):
                eref = _make_ep_ref()
                amt = float(val_dkk_arr[v_pos])
                v_pos += 1
                typ = typologies[int(rng_pack.integers(0, len(typologies)))]
                cbic = correspondent_banks[int(rng_pack.integers(0, len(correspondent_banks)))]
                tm_rec = {
                    "episode_ref": eref,
                    "hub_code": _hub_out(h, d),
                    "alert_date": _fmt_date(d, rng_pack),
                    "estimated_chain_dkk": f"{amt:.2f}",
                    "disposition_status": "CONFIRMED_AML_STRUCTURING",
                    "structuring_typology": typ,
                    "ingestion_batch_id": batch_id,
                    "_canon_hub": h,
                    "_iso_date": d.isoformat(),
                }
                if is_opt:
                    opt_day_confirmed_tm.append(tm_rec)
                else:
                    tm_rows_all.append(tm_rec)

                # FIU inquiry arrives 1-4 days post-clearing (capped at 2026-12-31)
                rfi_d = min(WD.HIST_END, d + dt.timedelta(days=int(rng_pack.integers(1, 5))))
                fiu_rows_all.append({
                    "inquiry_id": f"RFI-{d.strftime('%y%m')}-{_hex_tag(rng_pack, 'RFI11', ep_counter)}",
                    "episode_ref": eref,
                    "hub_code": _hub_out(h, d),
                    "clearing_date": _fmt_date(d, rng_pack),
                    "inquiry_received_date": _fmt_date(rfi_d, rng_pack),
                    "correspondent_bic": cbic,
                    "estimated_chain_dkk": f"{amt:.2f}",
                    "inquiry_disposition": "CONFIRMED_AML_STRUCTURING",
                    "section26_batch_id": fiu_batch,
                })

            # 2) Detected by TM ONLY (n10)
            for _ in range(c10):
                eref = _make_ep_ref()
                amt = float(val_dkk_arr[v_pos])
                v_pos += 1
                typ = typologies[int(rng_pack.integers(0, len(typologies)))]
                tm_rec = {
                    "episode_ref": eref,
                    "hub_code": _hub_out(h, d),
                    "alert_date": _fmt_date(d, rng_pack),
                    "estimated_chain_dkk": f"{amt:.2f}",
                    "disposition_status": "CONFIRMED_AML_STRUCTURING",
                    "structuring_typology": typ,
                    "ingestion_batch_id": batch_id,
                    "_canon_hub": h,
                    "_iso_date": d.isoformat(),
                }
                if is_opt:
                    opt_day_confirmed_tm.append(tm_rec)
                else:
                    tm_rows_all.append(tm_rec)

            # 3) Detected by FIU/Correspondent ONLY (n01)
            for _ in range(c01):
                eref = _make_ep_ref()
                amt = float(val_dkk_arr[v_pos])
                v_pos += 1
                cbic = correspondent_banks[int(rng_pack.integers(0, len(correspondent_banks)))]
                rfi_d = min(WD.HIST_END, d + dt.timedelta(days=int(rng_pack.integers(1, 6))))
                fiu_rows_all.append({
                    "inquiry_id": f"RFI-{d.strftime('%y%m')}-{_hex_tag(rng_pack, 'RFI01', ep_counter)}",
                    "episode_ref": eref,
                    "hub_code": _hub_out(h, d),
                    "clearing_date": _fmt_date(d, rng_pack),
                    "inquiry_received_date": _fmt_date(rfi_d, rng_pack),
                    "correspondent_bic": cbic,
                    "estimated_chain_dkk": f"{amt:.2f}",
                    "inquiry_disposition": "CONFIRMED_AML_STRUCTURING",
                    "section26_batch_id": fiu_batch,
                })

            # 4) Benign cleared commercial false alarms in TM (~1.58x confirmed volume)
            n_ben_tm = int(rng_pack.poisson(max(1.0, (c11 + c10) * 1.55 + 0.8)))
            for _ in range(n_ben_tm):
                eref = _make_ep_ref()
                amt = round(float(rng_pack.lognormal(math.log(0.062) - 0.08, 0.40) * 1_000_000.0), 2)
                typ = typologies[int(rng_pack.integers(0, len(typologies)))]
                tm_rec = {
                    "episode_ref": eref,
                    "hub_code": _hub_out(h, d),
                    "alert_date": _fmt_date(d, rng_pack),
                    "estimated_chain_dkk": f"{amt:.2f}",
                    "disposition_status": "CLEARED_BENIGN_COMMERCIAL",
                    "structuring_typology": typ,
                    "ingestion_batch_id": batch_id,
                    "_canon_hub": h,
                    "_iso_date": d.isoformat(),
                }
                if is_opt:
                    opt_day_benign_tm.append(tm_rec)
                else:
                    tm_rows_all.append(tm_rec)

            # 5) Benign cleared commercial RFIs in FIU (~0.85x confirmed FIU)
            n_ben_fiu = int(rng_pack.poisson(max(0.5, (c11 + c01) * 0.85 + 0.35)))
            for _ in range(n_ben_fiu):
                eref = _make_ep_ref()
                amt = round(float(rng_pack.lognormal(math.log(0.075) - 0.08, 0.42) * 1_000_000.0), 2)
                cbic = correspondent_banks[int(rng_pack.integers(0, len(correspondent_banks)))]
                rfi_d = min(WD.HIST_END, d + dt.timedelta(days=int(rng_pack.integers(1, 5))))
                fiu_rows_all.append({
                    "inquiry_id": f"RFI-{d.strftime('%y%m')}-{_hex_tag(rng_pack, 'RFIB', ep_counter)}",
                    "episode_ref": eref,
                    "hub_code": _hub_out(h, d),
                    "clearing_date": _fmt_date(d, rng_pack),
                    "inquiry_received_date": _fmt_date(rfi_d, rng_pack),
                    "correspondent_bic": cbic,
                    "estimated_chain_dkk": f"{amt:.2f}",
                    "inquiry_disposition": "CLEARED_BENIGN_COMMERCIAL",
                    "section26_batch_id": fiu_batch,
                })

    # Split 2026-12-18 (optimization day) TM alerts into:
    # - loaded shard (already inside tm_structuring_alerts_2024_2026.csv)
    # - un-ingested shard b5 (skipped by 5-min dwell buffer: ~half of 2026-12-18 across all 7 hubs uniformly)
    rng_pack.shuffle(opt_day_confirmed_tm)
    rng_pack.shuffle(opt_day_benign_tm)
    # Keep ~100% of 2026-12-18 confirmed alerts inside b5 (one single day = ~16-22 confirmed episodes uniformly across hubs!)
    # and half of benign in loaded shard + half in b5 so a1 has both loaded and orphan keys.
    b5_confirmed = opt_day_confirmed_tm[:]  # all confirmed alerts on 2026-12-18 (~15-22 rows, < 0.15 bps shift!)
    half_ben = len(opt_day_benign_tm) // 2
    a1_loaded_ben = opt_day_benign_tm[:half_ben]
    b5_benign = opt_day_benign_tm[half_ben:]

    # Put a1_loaded_ben into main tm_rows_all; keep b5_confirmed + b5_benign ONLY in drop_b5!
    tm_rows_all.extend(a1_loaded_ben)

    # Dedicated auxiliary RNG for non-core realism attributes so rng_pack stays 100% invariant
    rng_aux = np.random.default_rng(core.SEED + 19901)

    # Write clearing_drop_a1_20261218.csv (headers for ALL 2026-12-18 alerts: both loaded & orphan b5!)
    a1_all_src = a1_loaded_ben + b5_confirmed + b5_benign
    rng_pack.shuffle(a1_all_src)
    b5_ep_set = {r["episode_ref"] for r in (b5_confirmed + b5_benign)}
    a1_rows = []
    b5_rows = []
    for idx_r, rec in enumerate(a1_all_src):
        in_b5 = rec["episode_ref"] in b5_ep_set
        bkey = f"CBK-20261218-B5-{idx_r % 5 + 1:02d}" if in_b5 else f"CBK-20261218-B1-{idx_r % 4 + 1:02d}"
        a1_rows.append({
            "clearing_batch_key": bkey,
            "episode_ref": rec["episode_ref"],
            "hub_code": rec["_canon_hub"],
            "alert_date": rec["_iso_date"],
            "channel_source": "TM_RULE_ENGINE_DK",
            "clearing_cycle_id": "KPR-CYC-20261218-N1",
            "rail_scope": "COMMERCIAL_INSTANT_RAIL",
        })
        if in_b5:
            b5_rows.append({
                "clearing_batch_key": bkey,
                "episode_ref": rec["episode_ref"],
                "hub_code": rec["_canon_hub"],
                "alert_date": rec["_iso_date"],
                "estimated_chain_dkk": rec["estimated_chain_dkk"],
                "disposition_status": rec["disposition_status"],
                "structuring_typology": rec["structuring_typology"],
                "ingestion_batch_id": "KPR-TM-20261218-B5",
                "rail_scope": "COMMERCIAL_INSTANT_RAIL",
            })

    _write_csv(
        os.path.join(target_dir, F["drop_a1"]),
        ["clearing_batch_key", "episode_ref", "hub_code", "alert_date", "channel_source", "clearing_cycle_id", "rail_scope"],
        a1_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["drop_b5"]),
        [
            "clearing_batch_key", "episode_ref", "hub_code", "alert_date",
            "estimated_chain_dkk", "disposition_status", "structuring_typology",
            "ingestion_batch_id", "rail_scope",
        ],
        b5_rows,
    )

    # Write unlabelled distractors b7 (INTERNAL_TREASURY_NOSTRO) and b8 (LEGACY_CUSTODY_SANDBOX)
    # Using identical payload column shape so b5 blends naturally beside b7 and b8!
    b7_rows = []
    for k in range(112):
        h = HUBS[int(rng_pack.integers(0, len(HUBS)))]
        amt = round(float(rng_pack.lognormal(math.log(2.4) - 0.15, 0.55) * 1_000_000.0), 2)
        b7_sub = int(rng_aux.integers(1, 7))
        b7_disp = "CONFIRMED_AML_STRUCTURING" if float(rng_aux.random()) < 0.21 else "CLEARED_BENIGN_COMMERCIAL"
        b7_rows.append({
            "clearing_batch_key": f"CBK-20261218-B7-{b7_sub:02d}",
            "episode_ref": f"NOS-261218-{_hex_tag(rng_pack, 'B7', k)}",
            "hub_code": h,
            "alert_date": "2026-12-18",
            "estimated_chain_dkk": f"{amt:.2f}",
            "disposition_status": b7_disp,
            "structuring_typology": "TREASURY_FX_SWEEP_BATCH",
            "ingestion_batch_id": "KPR-NOS-20261218-B7",
            "rail_scope": "INTERNAL_TREASURY_NOSTRO",
        })
    _write_csv(
        os.path.join(target_dir, F["drop_b7"]),
        [
            "clearing_batch_key", "episode_ref", "hub_code", "alert_date",
            "estimated_chain_dkk", "disposition_status", "structuring_typology",
            "ingestion_batch_id", "rail_scope",
        ],
        b7_rows,
    )

    b8_rows = []
    for k in range(86):
        h = HUBS[int(rng_pack.integers(0, len(HUBS)))]
        amt = round(float(rng_pack.lognormal(math.log(0.95) - 0.12, 0.48) * 1_000_000.0), 2)
        b8_sub = int(rng_aux.integers(1, 5))
        b8_disp = "CONFIRMED_AML_STRUCTURING" if float(rng_aux.random()) < 0.24 else "CLEARED_BENIGN_COMMERCIAL"
        b8_rows.append({
            "clearing_batch_key": f"CBK-20261218-B8-{b8_sub:02d}",
            "episode_ref": f"CUS-261218-{_hex_tag(rng_pack, 'B8', k)}",
            "hub_code": h,
            "alert_date": "2026-12-18",
            "estimated_chain_dkk": f"{amt:.2f}",
            "disposition_status": b8_disp,
            "structuring_typology": "PENSION_CUSTODY_REPLAY",
            "ingestion_batch_id": "KPR-CUS-20261218-B8",
            "rail_scope": "LEGACY_CUSTODY_SANDBOX",
        })
    _write_csv(
        os.path.join(target_dir, F["drop_b8"]),
        [
            "clearing_batch_key", "episode_ref", "hub_code", "alert_date",
            "estimated_chain_dkk", "disposition_status", "structuring_typology",
            "ingestion_batch_id", "rail_scope",
        ],
        b8_rows,
    )

    # Inject ~1.4% exact duplicate batch retransmission rows in TM alerts and ~1.3% in FIU inquiries
    n_tm_dup = int(round(len(tm_rows_all) * 0.014))
    dup_tm_idx = rng_pack.choice(len(tm_rows_all), size=n_tm_dup, replace=False)
    for idx_d in dup_tm_idx:
        copy_r = dict(tm_rows_all[int(idx_d)])
        copy_r["ingestion_batch_id"] = copy_r["ingestion_batch_id"] + "-RETRY"
        tm_rows_all.append(copy_r)
    rng_pack.shuffle(tm_rows_all)

    tm_fields = [
        "episode_ref", "hub_code", "alert_date", "estimated_chain_dkk",
        "disposition_status", "structuring_typology", "ingestion_batch_id",
    ]
    _write_csv(
        os.path.join(target_dir, F["tm_alerts"]),
        tm_fields,
        [{k: r[k] for k in tm_fields} for r in tm_rows_all],
    )

    n_fiu_dup = int(round(len(fiu_rows_all) * 0.013))
    dup_fiu_idx = rng_pack.choice(len(fiu_rows_all), size=n_fiu_dup, replace=False)
    for idx_d in dup_fiu_idx:
        copy_r = dict(fiu_rows_all[int(idx_d)])
        copy_r["section26_batch_id"] = copy_r["section26_batch_id"] + "-RETRY"
        fiu_rows_all.append(copy_r)
    rng_pack.shuffle(fiu_rows_all)

    fiu_fields = [
        "inquiry_id", "episode_ref", "hub_code", "clearing_date",
        "inquiry_received_date", "correspondent_bic", "estimated_chain_dkk",
        "inquiry_disposition", "section26_batch_id",
    ]
    _write_csv(os.path.join(target_dir, F["fiu_rfis"]), fiu_fields, fiu_rows_all)

    # Write clearing_ops_calendar_2024_2026.csv (12 quarterly 15-day STATUTORY_CLOSE_FREEZE blocks + benign IT ops)
    ops_rows = []
    ev_seq = 401
    for a, b in WD.FREEZE_BLOCKS_HIST:
        ev_seq += int(rng_pack.integers(2, 7))
        q_num = (a.month - 1) // 3 + 1
        ops_rows.append({
            "event_id": f"OPS-{a.year}-{ev_seq:04d}",
            "start_date": a.isoformat(),
            "end_date": b.isoformat(),
            "calendar_days": (b - a).days + 1,
            "event_category": "STATUTORY_CLOSE_FREEZE",
            "change_ticket_ref": f"CHG-KPR-{a.year}Q{q_num}-FIN",
            "ops_owner": WD.PEOPLE["clearing_ops"],
            "description": f"Q{q_num} {a.year} statutory settlement close and regulatory reporting freeze window",
        })
    # Add ~176 realistic benign IT/clearing operations events across 2024-2026 (strictly <= 2026-12-31, avoiding Dec 23-26 & Jan 1)
    for yr in (2024, 2025, 2026):
        for mo in range(1, 13):
            for _ in range(int(rng_pack.integers(4, 7))):
                ev_seq += int(rng_pack.integers(1, 6))
                cat, desc = WD.BENIGN_OPS_EVENTS[int(rng_pack.integers(0, len(WD.BENIGN_OPS_EVENTS)))]
                day_s = int(rng_pack.integers(1, 27))
                sd = dt.date(yr, mo, day_s)
                dur = int(rng_pack.integers(1, 4))
                ed = min(dt.date(yr, 12, 31), sd + dt.timedelta(days=dur - 1))
                if sd.month == 1 and sd.day == 1:
                    sd = dt.date(yr, 1, int(rng_aux.integers(3, 12)))
                    ed = sd + dt.timedelta(days=dur - 1)
                elif (sd.month == 12 and sd.day >= 23) or (ed.month == 12 and ed.day >= 23):
                    sd = dt.date(yr, 12, int(rng_aux.integers(16, 21)))
                    ed = sd + dt.timedelta(days=dur - 1)
                ops_rows.append({
                    "event_id": f"OPS-{yr}-{ev_seq:04d}",
                    "start_date": sd.isoformat(),
                    "end_date": ed.isoformat(),
                    "calendar_days": (ed - sd).days + 1,
                    "event_category": cat,
                    "change_ticket_ref": f"CHG-IT-{yr}-{_hex_tag(rng_pack, cat, ev_seq)[:5]}",
                    "ops_owner": WD.PEOPLE["clearing_ops"] if ev_seq % 2 == 0 else WD.PEOPLE["lead_surveillance"],
                    "description": desc,
                })
    ops_rows.sort(key=lambda r: (r["start_date"], r["event_id"]))
    _write_csv(
        os.path.join(target_dir, F["ops_cal"]),
        ["event_id", "start_date", "end_date", "calendar_days", "event_category", "change_ticket_ref", "ops_owner", "description"],
        ops_rows,
    )

    # Write s3_landing_audit_log_2026q4.csv (Q4 2026: Oct 1 .. Dec 31, ~143 rows)
    # Normal nights: ETL cycle runs ~02:30Z; drops upload between 01:45Z and 02:20Z (dwell 600-2700s).
    # Optimization day 2026-12-18: ETL cycle pulled forward to 02:04:10Z!
    #   a1 uploaded 01:55:10Z (dwell 540s -> INGESTED)
    #   b1 uploaded 01:57:05Z (dwell 425s -> INGESTED, primary payload shard already loaded)
    #   b7 uploaded 01:58:24Z (dwell 346s -> SKIPPED_SCOPE_FILTER)
    #   b8 uploaded 01:59:52Z (dwell 258s -> SKIPPED_SCOPE_FILTER)
    #   b5 uploaded 02:01:30Z (dwell 160s < 300s -> SKIPPED_DWELL_BUFFER)
    sha_a1 = _sha_prefix(os.path.join(target_dir, F["drop_a1"]))
    sha_b1 = hashlib.sha256(b"20261218-B1").hexdigest()[:12]
    sha_b5 = _sha_prefix(os.path.join(target_dir, F["drop_b5"]))
    sha_b7 = _sha_prefix(os.path.join(target_dir, F["drop_b7"]))
    sha_b8 = _sha_prefix(os.path.join(target_dir, F["drop_b8"]))

    s3_rows = []
    q4_start = dt.date(2026, 10, 1)
    q4_end = dt.date(2026, 12, 31)
    cur_d = q4_start
    while cur_d <= q4_end:
        ds = cur_d.strftime("%Y%m%d")
        if cur_d == WD.OPTIMIZATION_DAY:
            cyc_ts = dt.datetime(2026, 12, 18, 2, 4, 10, tzinfo=WD.UTC)
            opt_entries = [
                ("DRP-20261218-A1", F["drop_a1"], "TM_ALERT_HEADER", "COMMERCIAL_INSTANT_RAIL",
                 dt.datetime(2026, 12, 18, 1, 55, 10, tzinfo=WD.UTC), "INGESTED", len(a1_rows), sha_a1, "tm_structuring_alerts"),
                ("DRP-20261218-B1", "clearing_drop_b1_20261218.csv", "TM_ALERT_PAYLOAD", "COMMERCIAL_INSTANT_RAIL",
                 dt.datetime(2026, 12, 18, 1, 57, 5, tzinfo=WD.UTC), "INGESTED", len(a1_loaded_ben), sha_b1, "tm_structuring_alerts"),
                ("DRP-20261218-B7", F["drop_b7"], "TREASURY_NOSTRO_SWEEP", "INTERNAL_TREASURY_NOSTRO",
                 dt.datetime(2026, 12, 18, 1, 58, 24, tzinfo=WD.UTC), "SKIPPED_SCOPE_FILTER", len(b7_rows), sha_b7, "tm_structuring_alerts"),
                ("DRP-20261218-B8", F["drop_b8"], "CUSTODY_MIGRATION_SANDBOX", "LEGACY_CUSTODY_SANDBOX",
                 dt.datetime(2026, 12, 18, 1, 59, 52, tzinfo=WD.UTC), "SKIPPED_SCOPE_FILTER", len(b8_rows), sha_b8, "tm_structuring_alerts"),
                ("DRP-20261218-B5", F["drop_b5"], "TM_ALERT_PAYLOAD", "COMMERCIAL_INSTANT_RAIL",
                 dt.datetime(2026, 12, 18, 2, 1, 30, tzinfo=WD.UTC), "SKIPPED_DWELL_BUFFER", len(b5_rows), sha_b5, "tm_structuring_alerts"),
            ]
            for did, fn, fam, scope, uts, st, rc, sh, tbl in opt_entries:
                s3_rows.append({
                    "drop_id": did,
                    "s3_key": f"instant-rail/surveillance/daily-drops/{fn}",
                    "feed_family": fam,
                    "rail_scope": scope,
                    "upload_utc": uts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "etl_cycle_start_utc": cyc_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "dwell_seconds": int((cyc_ts - uts).total_seconds()),
                    "ingest_status": st,
                    "row_count": rc,
                    "sha256_prefix": sh,
                    "target_table": tbl,
                })
        else:
            # Post-optimization cycles from Dec 19 onward run ~02:04Z; earlier cycles ~02:30Z
            base_min = 4 if cur_d > WD.OPTIMIZATION_DAY else 30
            cyc_sec = int(rng_pack.integers(0, 55))
            cyc_ts = dt.datetime(cur_d.year, cur_d.month, cur_d.day, 2, base_min, cyc_sec, tzinfo=WD.UTC)
            # Normal daily paired ingestion (header a1 + payload b1) with generous realistic dwell 420-2600s
            dwell_a = int(rng_pack.integers(900, 2600))
            dwell_b = int(rng_pack.integers(420, dwell_a - 90))
            u_a = cyc_ts - dt.timedelta(seconds=dwell_a)
            u_b = cyc_ts - dt.timedelta(seconds=dwell_b)
            n_r = int(rng_pack.integers(32, 74))
            for tag, fam, uts, dw in (("A1", "TM_ALERT_HEADER", u_a, dwell_a), ("B1", "TM_ALERT_PAYLOAD", u_b, dwell_b)):
                fn = f"clearing_drop_{tag.lower()}_{ds}.csv"
                s3_rows.append({
                    "drop_id": f"DRP-{ds}-{tag}",
                    "s3_key": f"instant-rail/surveillance/daily-drops/{fn}",
                    "feed_family": fam,
                    "rail_scope": "COMMERCIAL_INSTANT_RAIL",
                    "upload_utc": uts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "etl_cycle_start_utc": cyc_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "dwell_seconds": dw,
                    "ingest_status": "INGESTED",
                    "row_count": n_r,
                    "sha256_prefix": hashlib.sha256(f"{ds}-{tag}".encode()).hexdigest()[:12],
                    "target_table": "tm_structuring_alerts",
                })
            # Occasional out-of-scope treasury drop logged cleanly
            if cur_d.weekday() == 4:
                dw_n = int(rng_pack.integers(380, 1800))
                u_n = cyc_ts - dt.timedelta(seconds=dw_n)
                s3_rows.append({
                    "drop_id": f"DRP-{ds}-N7",
                    "s3_key": f"instant-rail/surveillance/daily-drops/clearing_drop_n7_{ds}.csv",
                    "feed_family": "TREASURY_NOSTRO_SWEEP",
                    "rail_scope": "INTERNAL_TREASURY_NOSTRO",
                    "upload_utc": u_n.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "etl_cycle_start_utc": cyc_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "dwell_seconds": dw_n,
                    "ingest_status": "SKIPPED_SCOPE_FILTER",
                    "row_count": int(rng_pack.integers(60, 140)),
                    "sha256_prefix": hashlib.sha256(f"{ds}-N7".encode()).hexdigest()[:12],
                    "target_table": "tm_structuring_alerts",
                })
        cur_d += dt.timedelta(days=1)

    _write_csv(
        os.path.join(target_dir, F["s3_log"]),
        [
            "drop_id", "s3_key", "feed_family", "rail_scope", "upload_utc",
            "etl_cycle_start_utc", "dwell_seconds", "ingest_status",
            "row_count", "sha256_prefix", "target_table",
        ],
        s3_rows,
    )

    # Emit the 600+ line production clearing ETL script
    etl_template.write_etl_script(target_dir, F["etl_script"])


def _build_step2_file(target_dir, d2, rng_pack):
    """Generate app_dispute_cases_2023_2026.csv directly from core.py's d2 arrays."""
    bdays_by_yr = {
        2023: _business_days_in_range(dt.date(2023, 1, 2), dt.date(2023, 12, 29)),
        2024: _business_days_in_range(dt.date(2024, 1, 2), dt.date(2024, 12, 31)),
        2025: _business_days_in_range(dt.date(2025, 1, 2), dt.date(2025, 12, 31)),
        # Matured H1 2026 cohorts completing 120 business days by 2026-12-31
        2026: _business_days_in_range(dt.date(2026, 1, 2), dt.date(2026, 7, 8)),
    }
    outcome_map = {
        1: "CONFIRMED_APP_FRAUD_LOSS",
        2: "CLEARED_COMMERCIAL_DISPUTE",
        3: "PILOT_BILATERAL_CLAWBACK",
        0: "OPEN_AT_120D",
    }
    channels = ["MOBILE_A2A_INSTANT", "CORP_PORTAL_SEPA_INST", "API_MERCHANT_PAYOUT"]

    rows = []
    case_seq = 20017
    for h in HUBS:
        dh = d2[h]
        T_arr, E_arr, yr_arr, amt_arr = dh["T"], dh["E"], dh["yr"], dh["amt"]
        for i in range(len(T_arr)):
            case_seq += int(rng_pack.integers(1, 7))
            yr = int(yr_arr[i])
            bdays = bdays_by_yr[yr]
            open_d = bdays[int(rng_pack.integers(0, len(bdays)))]
            ev = int(E_arr[i])
            dur = max(0.0001, round(float(T_arr[i]), 4))
            if ev == 0:
                res_d_str = ""
                dur = float(core.HORIZON_S2)
            else:
                res_d = _add_business_days(open_d, max(1, int(round(dur))))
                res_d_str = _fmt_date(res_d, rng_pack, legacy_chance=0.55)
            rows.append({
                "case_id": f"APP-{yr}-{_hex_tag(rng_pack, h, case_seq)}",
                "hub_code": _hub_out(h, open_d),
                "open_date": _fmt_date(open_d, rng_pack, legacy_chance=0.55),
                "resolution_date": res_d_str,
                "resolution_business_days": f"{dur:.4f}",
                "dispute_dkk": f"{float(amt_arr[i]) * 1_000_000.0:.2f}",
                "terminal_outcome": outcome_map[ev],
                "channel_type": channels[int(rng_pack.integers(0, len(channels)))],
                "adjudication_batch_id": f"ADJ-{yr}Q{(open_d.month - 1)//3 + 1}-{case_seq % 9 + 1:02d}",
            })

    # Add ~1.35% exact duplicate transmission rows (~518 rows)
    n_dup = int(round(len(rows) * 0.0135))
    dup_idx = rng_pack.choice(len(rows), size=n_dup, replace=False)
    for idx_d in dup_idx:
        copy_r = dict(rows[int(idx_d)])
        copy_r["adjudication_batch_id"] = copy_r["adjudication_batch_id"] + "-DUP"
        rows.append(copy_r)
    rng_pack.shuffle(rows)

    _write_csv(
        os.path.join(target_dir, F["app_disputes"]),
        [
            "case_id", "hub_code", "open_date", "resolution_date",
            "resolution_business_days", "dispute_dkk", "terminal_outcome",
            "channel_type", "adjudication_batch_id",
        ],
        rows,
    )


def _build_step3_files(target_dir, d3, rng_pack):
    """Generate pkyc_monitored_wallet_roster_2024_2026.csv and pkyc_wallet_reviews_2024_2026.csv."""
    tiers = ["TIER_1_STANDARD", "TIER_2_ELEVATED", "TIER_3_CROSSBORDER"]
    sectors = [
        "FREIGHT_FORWARDING", "WHOLESALE_ELECTRONICS", "AGRI_TRADING",
        "CONSTRUCTION_SUBCONTRACT", "MARITIME_SERVICES", "HOSPITALITY_POS",
        "E_COMMERCE_MARKETPLACE", "B2B_LOGISTICS",
    ]
    epoch_0 = dt.datetime(2024, 1, 1, 0, 0, 0, tzinfo=WD.UTC)
    total_sec = float(WD.HIST_N_DAYS * 86400)  # 1,096 * 86,400 seconds across 2024-01-01..2026-12-31

    roster_rows = []
    review_rows = []
    rev_seq = 500019

    for h in HUBS:
        dh = d3[h]
        p = core.S3_PARAMS[h]
        # Deterministic unique non-sequential wallet IDs per hub
        wallet_id_map = {}
        wallet_tier_map = {}
        w_salt = 10031
        for wi in range(core.N_WALLETS_HIST):
            w_salt += int(rng_pack.integers(3, 19))
            wid = f"WAL-{h[:3]}-{w_salt:06d}"
            tier = tiers[int(rng_pack.integers(0, len(tiers)))]
            sec = sectors[int(rng_pack.integers(0, len(sectors)))]
            ob_year = int(rng_pack.integers(2019, 2024))
            ob_day = dt.date(ob_year, 1, 1) + dt.timedelta(days=int(rng_pack.integers(0, 360)))
            wallet_id_map[wi] = wid
            wallet_tier_map[wi] = tier
            roster_rows.append({
                "wallet_id": wid,
                "hub_code": h,
                "onboard_date": ob_day.isoformat(),
                "account_status": "ACTIVE_2024_2026",
                "wallet_tier": tier,
                "merchant_sector": sec,
            })

        # Add distinct per-hub CLOSED_PRE_2024 wallets with earlier lower numeric IDs (001xxx-009xxx)
        # while consuming the exact same rng_pack draws so downstream active review streams stay invariant
        closed_salt = 1007
        for cj in range(WD.HUB_META[h]["closed_pre2024"]):
            step_c = int(rng_pack.integers(3, 17))
            closed_salt += min(step_c, 13)
            wid = f"WAL-{h[:3]}-{closed_salt:06d}"
            ob_year = int(rng_pack.integers(2018, 2022))
            ob_day = dt.date(ob_year, 1, 1) + dt.timedelta(days=int(rng_pack.integers(0, 350)))
            roster_rows.append({
                "wallet_id": wid,
                "hub_code": h,
                "onboard_date": ob_day.isoformat(),
                "account_status": "CLOSED_PRE_2024",
                "wallet_tier": tiers[int(rng_pack.integers(0, len(tiers)))],
                "merchant_sector": sectors[int(rng_pack.integers(0, len(sectors)))],
            })

        # Calibrate ILLICIT_MULE annualized flow DKK exactly to core.py's d3[h]["mean_flow_m"]
        r_w = dh["w_ids"]
        r_t = dh["r_times"]
        r_s = dh["r_states"]
        n_mule = int(np.sum(r_s == 1))
        sigma_ln = 0.20
        raw_fl = rng_pack.lognormal(math.log(p["flow_m"]) - 0.5 * sigma_ln**2, sigma_ln, size=n_mule)
        raw_fl = raw_fl * (dh["mean_flow_m"] / float(raw_fl.mean()))
        fl_dkk = np.round(raw_fl * 1_000_000.0, 2)
        f_pos = 0

        for idx in range(len(r_t)):
            rev_seq += int(rng_pack.integers(1, 5))
            wi = int(r_w[idx])
            sec_off = float(r_t[idx]) / core.T_S3 * total_sec
            # Keep strictly inside [2024-01-01 00:00:01, 2026-12-31 23:59:58]
            sec_off = max(1.0, min(total_sec - 2.0, sec_off))
            ts = epoch_0 + dt.timedelta(seconds=sec_off)
            st = int(r_s[idx])
            if st == 1:
                state_str = "ILLICIT_MULE"
                flow_str = f"{float(fl_dkk[f_pos]):.2f}"
                f_pos += 1
            else:
                state_str = "STANDARD"
                flow_str = ""
            review_rows.append({
                "review_id": f"PKY-{ts.strftime('%y%m')}-{_hex_tag(rng_pack, h, rev_seq)}",
                "wallet_id": wallet_id_map[wi],
                "hub_code": _hub_out(h, ts.date()),
                "wallet_tier": wallet_tier_map[wi],
                "review_timestamp": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "verified_state": state_str,
                "verified_annualized_illicit_flow_dkk": flow_str,
                "review_batch_id": f"KYC-{ts.strftime('%Y%m')}-{(rev_seq % 7) + 1:02d}",
            })

    rng_pack.shuffle(roster_rows)
    _write_csv(
        os.path.join(target_dir, F["pkyc_roster"]),
        ["wallet_id", "hub_code", "onboard_date", "account_status", "wallet_tier", "merchant_sector"],
        roster_rows,
    )

    # Inject ~0.78% exact duplicate pKYC review rows (~1,416 rows)
    n_dup = int(round(len(review_rows) * 0.0078))
    dup_idx = rng_pack.choice(len(review_rows), size=n_dup, replace=False)
    for idx_d in dup_idx:
        copy_r = dict(review_rows[int(idx_d)])
        copy_r["review_batch_id"] = copy_r["review_batch_id"] + "-RETRY"
        review_rows.append(copy_r)
    rng_pack.shuffle(review_rows)

    _write_csv(
        os.path.join(target_dir, F["pkyc_reviews"]),
        [
            "review_id", "wallet_id", "hub_code", "wallet_tier",
            "review_timestamp", "verified_state",
            "verified_annualized_illicit_flow_dkk", "review_batch_id",
        ],
        review_rows,
    )


def _build_plan_workbook(target_dir, rng_pack):
    """Generate clearing_hub_crosswalk_and_2027_plan.xlsx with 3 clean operational sheets:
    hub_code_crosswalk, clearing_plan_2027 (APPROVED_2027 + DRAFT_2026), ops_schedule_2027.
    """
    wb = openpyxl.Workbook()
    hdr_fill = PatternFill("solid", fgColor="1F3864")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111111")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_sheet(ws, headers, data_rows, widths):
        ws.append(headers)
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(1, ci)
            c.font = hdr_font
            c.fill = hdr_fill
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = border
        for r in data_rows:
            ws.append(r)
        for ri in range(2, ws.max_row + 1):
            for ci in range(1, len(headers) + 1):
                c = ws.cell(ri, ci)
                c.font = body_font
                c.border = border
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
        ws.freeze_panes = "A2"

    # Sheet 1: hub_code_crosswalk
    ws1 = wb.active
    ws1.title = "hub_code_crosswalk"
    cw_rows = []
    for h in HUBS:
        m = WD.HUB_META[h]
        cw_rows.append([
            m["legacy"], h, m["name"], m["region"], m["bic"],
            "2025-01-01", "COMMERCIAL_INSTANT_RAIL",
        ])
    _style_sheet(
        ws1,
        ["legacy_hub_code", "canonical_hub_code", "hub_name", "region_dk", "clearing_bic", "migration_effective_date", "rail_scope"],
        cw_rows,
        [18, 20, 30, 18, 16, 24, 26],
    )

    # Sheet 2: clearing_plan_2027 (binding APPROVED_2027 + superseded DRAFT_2026)
    ws2 = wb.create_sheet("clearing_plan_2027")
    plan_rows = []
    for h in HUBS:
        vol = float(core.VOL_2027_BN[h])
        d27 = int(core.S2_PARAMS[h]["d27"])
        w27 = int(core.S3_PARAMS[h]["w27"])
        # Superseded DRAFT_2026 rows (off by ~5-12% realistic planning revision)
        plan_rows.append([
            "DRAFT_2026", h, WD.HUB_META[h]["name"],
            round(vol * float(rng_pack.uniform(0.92, 1.07)), 2),
            int(round(d27 * float(rng_pack.uniform(0.89, 1.11)))),
            int(round(w27 * float(rng_pack.uniform(0.91, 1.09)))),
            2027, "2026-09-18",
        ])
        plan_rows.append([
            "APPROVED_2027", h, WD.HUB_META[h]["name"],
            vol, d27, w27, 2027, "2026-12-11",
        ])
    _style_sheet(
        ws2,
        [
            "plan_status", "hub_code", "hub_name",
            "projected_cleared_vol_dkk_bn", "planned_app_disputes_2027",
            "planned_active_pkyc_wallets_2027", "effective_year", "approval_date",
        ],
        plan_rows,
        [16, 12, 30, 28, 26, 30, 15, 16],
    )

    # Sheet 3: ops_schedule_2027 (6 bi-monthly 15-day freeze blocks = 90 days under APPROVED_2027,
    # plus superseded 4 quarterly blocks under DRAFT_2026 and benign IT maintenance windows)
    ws3 = wb.create_sheet("ops_schedule_2027")
    sched_rows = []
    # Superseded DRAFT_2026 kept 4 quarterly blocks (60 days)
    for idx_q, mo in enumerate((3, 6, 9, 12), start=1):
        a = dt.date(2027, mo, 1)
        b = dt.date(2027, mo, 15)
        sched_rows.append([
            f"SCH27-DRF-{idx_q:02d}", "DRAFT_2026", a.isoformat(), b.isoformat(),
            15, "STATUTORY_CLOSE_FREEZE", WD.PEOPLE["clearing_ops"],
            f"Draft Q{idx_q} 2027 quarterly statutory close freeze (superseded by bi-monthly directive)",
        ])
    # Binding APPROVED_2027: 6 bi-monthly 15-day blocks = 90 freeze days, 275 normal days
    for idx_b, (a, b) in enumerate(WD.FREEZE_BLOCKS_2027, start=1):
        sched_rows.append([
            f"SCH27-FRZ-{idx_b:02d}", "APPROVED_2027", a.isoformat(), b.isoformat(),
            15, "STATUTORY_CLOSE_FREEZE", WD.PEOPLE["clearing_ops"],
            f"Bi-monthly 2027 cutover statutory close and settlement reporting freeze block {idx_b}",
        ])
    # Benign planned IT maintenance windows in 2027
    benign_2027 = [
        ("2027-01-19", "2027-01-20", 2, "CERT_ROTATION", "Scheduled Q1 mTLS gateway certificate rotation"),
        ("2027-03-14", "2027-03-15", 2, "ISO20022_PATCH", "ISO 20022 pacs.008 schema validation patch"),
        ("2027-05-11", "2027-05-11", 1, "DR_FAILOVER_DRILL", "Semi-annual secondary clearing failover drill"),
        ("2027-07-18", "2027-07-19", 2, "SWIFT_KEY_ROLL", "Correspondent SWIFT RMA key rollover"),
        ("2027-09-21", "2027-09-22", 2, "CERT_ROTATION", "Scheduled Q3 mTLS gateway certificate rotation"),
        ("2027-11-08", "2027-11-08", 1, "DR_FAILOVER_DRILL", "Semi-annual secondary clearing failover drill"),
    ]
    for idx_m, (sd, ed, cd, cat, desc) in enumerate(benign_2027, start=1):
        sched_rows.append([
            f"SCH27-OPS-{idx_m:02d}", "APPROVED_2027", sd, ed, cd, cat,
            WD.PEOPLE["clearing_ops"], desc,
        ])
    _style_sheet(
        ws3,
        ["schedule_id", "plan_status", "start_date", "end_date", "calendar_days", "event_category", "change_owner", "description"],
        sched_rows,
        [16, 16, 14, 14, 15, 25, 20, 56],
    )

    out_path = os.path.join(target_dir, F["plan_xlsx"])
    wb.save(out_path)
    return out_path


def _build_context_and_distractors(target_dir, rng_pack):
    """Generate clearing_gateway_sla_log_2023_2026.csv (operations_log context artifact),
    retail_card_issuance_fees_2025_2026.csv (distractor #3), and
    branch_atm_cash_logistics_2026.csv (distractor #4).
    """
    # 1. Context artifact: quarterly Kattegat clearing-gateway operational SLA & throughput log (zero hub names)
    p99_latency_ms = [
        486, 512, 495, 534,
        462, 478, 459, 491,
        438, 446, 429, 452,
        418, 424, 412, 431,
    ]
    nb_rows = []
    base_vol = 612.4
    base_cnt = 148.2
    for yr in (2023, 2024, 2025, 2026):
        for q in range(1, 5):
            season = [0.95, 1.01, 0.98, 1.06][q - 1]
            growth = 1.0 + 0.042 * ((yr - 2023) + (q - 1) / 4.0)
            vol = round(base_vol * growth * season * float(rng_pack.uniform(0.985, 1.015)), 2)
            cnt = round(base_cnt * growth * season * float(rng_pack.uniform(0.985, 1.015)), 2)
            avg_tkt = round((vol * 1e9) / (cnt * 1e6), 2)
            pr_idx = (yr - 2023) * 4 + (q - 1)
            nb_rows.append({
                "period_quarter": f"{yr}-Q{q}",
                "platform_cleared_vol_dkk_bn": f"{vol:.2f}",
                "instant_tx_count_millions": f"{cnt:.2f}",
                "mean_instant_ticket_dkk": f"{avg_tkt:.2f}",
                "statutory_cash_threshold_dkk": 100000,
                "p99_settlement_latency_ms": p99_latency_ms[pr_idx],
            })
    _write_csv(
        os.path.join(target_dir, F["nb_bench"]),
        [
            "period_quarter", "platform_cleared_vol_dkk_bn",
            "instant_tx_count_millions", "mean_instant_ticket_dkk",
            "statutory_cash_threshold_dkk", "p99_settlement_latency_ms",
        ],
        nb_rows,
    )

    # 2. Distractor #3: retail_card_issuance_fees_2025_2026.csv (~1,176 rows)
    card_products = ["DANKORT_DEBIT", "VISA_DANKORT_COBADGE", "MASTERCARD_PREPAID", "CORPORATE_TRAVEL_DEBIT"]
    fee_types = ["NEW_CARD_EMBOSS", "EMERGENCY_REPLACEMENT", "PIN_MAILER_FEE", "EXPRESS_COURIER", "CARD_DESIGN_FEE", "TOKEN_PROVISION"]
    card_rows = []
    c_seq = 7003
    for yr in (2025, 2026):
        for mo in range(1, 13):
            for h in HUBS:
                for prod in card_products:
                    # 1 to 2 fee categories per hub-month-product
                    for _ in range(int(rng_pack.integers(1, 3))):
                        c_seq += int(rng_pack.integers(2, 11))
                        ft = fee_types[int(rng_pack.integers(0, len(fee_types)))]
                        qty = int(rng_pack.integers(45, 920))
                        unit_fee = float(rng_pack.choice([35.0, 50.0, 75.0, 125.0, 180.0]))
                        card_rows.append({
                            "fee_ledger_id": f"CRD-{yr}{mo:02d}-{c_seq:05d}",
                            "hub_code": h,
                            "billing_month": f"{yr}-{mo:02d}",
                            "card_product": prod,
                            "fee_category": ft,
                            "cards_billed": qty,
                            "unit_fee_dkk": f"{unit_fee:.2f}",
                            "total_fee_dkk": f"{qty * unit_fee:.2f}",
                            "rail_scope": "RETAIL_CARD_ISSUANCE",
                        })
    rng_pack.shuffle(card_rows)
    _write_csv(
        os.path.join(target_dir, F["dist_cards"]),
        [
            "fee_ledger_id", "hub_code", "billing_month", "card_product",
            "fee_category", "cards_billed", "unit_fee_dkk", "total_fee_dkk", "rail_scope",
        ],
        card_rows,
    )

    # 3. Distractor #4: branch_atm_cash_logistics_2026.csv (~648 rows)
    carriers = ["NOKAS_DK", "LOOMIS_NORDIC", "SECURITAS_CASH_DK"]
    atm_rows = []
    a_seq = 3011
    for wk in range(1, 53):
        run_d = dt.date(2026, 1, 1) + dt.timedelta(days=(wk - 1) * 7 + int(rng_pack.integers(0, 5)))
        if run_d > dt.date(2026, 12, 31):
            run_d = dt.date(2026, 12, 29)
        for h in HUBS:
            for run_i in range(int(rng_pack.integers(1, 3))):
                a_seq += int(rng_pack.integers(3, 13))
                cassettes = int(rng_pack.integers(6, 28))
                cash_m = round(cassettes * float(rng_pack.uniform(0.18, 0.34)), 3)
                atm_rows.append({
                    "dispatch_id": f"ATM26-{a_seq:05d}",
                    "hub_code": h,
                    "service_date": run_d.isoformat(),
                    "courier_vendor": carriers[int(rng_pack.integers(0, len(carriers)))],
                    "terminal_count": int(rng_pack.integers(4, 18)),
                    "cassettes_loaded": cassettes,
                    "cash_replenished_dkk_m": f"{cash_m:.3f}",
                    "armoured_route_cost_dkk": f"{round(float(rng_pack.uniform(4200, 11800)), 2):.2f}",
                    "rail_scope": "BRANCH_ATM_SETTLEMENT",
                })
    rng_pack.shuffle(atm_rows)
    _write_csv(
        os.path.join(target_dir, F["dist_atm"]),
        [
            "dispatch_id", "hub_code", "service_date", "courier_vendor",
            "terminal_count", "cassettes_loaded", "cash_replenished_dkk_m",
            "armoured_route_cost_dkk", "rail_scope",
        ],
        atm_rows,
    )


def write_all(target_dir):
    """Run core.py's frozen RNG draws first and cut every file into target_dir."""
    rng_core = np.random.default_rng(core.SEED)
    d1, _ = core.simulate_s1(rng_core)
    d2, _ = core.simulate_s2(rng_core)
    d3, _ = core.simulate_s3(rng_core)

    rng_pack = np.random.default_rng(core.SEED + 9901)
    _build_step1_and_etl_files(target_dir, d1, rng_pack)
    _build_step2_file(target_dir, d2, rng_pack)
    _build_step3_files(target_dir, d3, rng_pack)
    _build_plan_workbook(target_dir, rng_pack)
    _build_context_and_distractors(target_dir, rng_pack)
