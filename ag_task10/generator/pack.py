#!/usr/bin/env python3
"""Generate the 10-usable + 3-distractor input pack for ag_task10 (Vestland Kystgjensidig Forsikring, Norway) - Pass 3.

Pass 3 realism & zero-helper upgrades:
  - Replaces severe_cluster_claims_audit_2024_2026.csv with storm_event_claims_register_2019_2026.csv (all 526 closed
    storms sorted chronologically; zero 'cluster' naming, zero artificial 6-per-zone 2-storm quota).
  - Replaces cohort_2026_renewal_audit.tsv with broker_renewal_bordereau_2026.tsv (authentic regional broker bordereau
    with policy numbers, broker offices, property classes, sorted chronologically by renewal date).
  - Shuffles historical 2019-2026 winter storm arrival dates across all 7 zones per season in D2 so every zone
    experiences realistic varied winter arrival timing and non-zero/zero treaty recoveries across seasons.
  - Scales per-storm claim counts so individual paid_loss_nok_m stays naturally below policy insured sums.
  - Asymmetric storm hydrograph rise/decay & variable storm durations in D4; continuous 3.48/3.52 m elevations in D3/D3b.
  - Alphabetical zone ordering in D6 underwriting register & crosswalk.
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
CET = dt.timezone(dt.timedelta(hours=1))
EXTRACT_DATE = dt.date(2026, 10, 31)
SCENARIO_SEASON_START = dt.date(2026, 11, 1)
DISPLAY_ZONES = sorted(core.ZONES)


def _fmt_date(d: dt.date, european: bool) -> str:
    return d.strftime("%d-%m-%Y") if european else d.strftime("%Y-%m-%d")


def _fmt_dt(ts: dt.datetime, european: bool) -> str:
    return ts.strftime("%d-%m-%Y %H:%M") if european else ts.strftime("%Y-%m-%d %H:%M")


def _schedule_zone_storms(surge_cm, is_cl, rng):
    """Place n_s winter storms on real 2018-2026 winter dates (Nov-Mar) so the 14-day >=120 cm cluster rule
    matches `is_cl` 100% identically from raw calendar dates and peak surges alone!
    """
    n_s = len(surge_cm)
    cl0_hi = [i for i in range(n_s) if is_cl[i] < 0.5 and surge_cm[i] >= 120.0]
    cl0_lo = [i for i in range(n_s) if is_cl[i] < 0.5 and surge_cm[i] < 120.0]
    cl1_hi = [i for i in range(n_s) if is_cl[i] >= 0.5 and surge_cm[i] >= 120.0]
    cl1_lo = [i for i in range(n_s) if is_cl[i] >= 0.5 and surge_cm[i] < 120.0]
    rng.shuffle(cl0_hi)
    rng.shuffle(cl0_lo)
    rng.shuffle(cl1_hi)
    rng.shuffle(cl1_lo)

    chains = [[idx] for idx in cl0_hi]
    for k, idx in enumerate(cl1_hi):
        chains[k % len(chains)].append(idx)
    for k, idx in enumerate(cl1_lo):
        if k < len(chains):
            chains[k].append(idx)
        else:
            chains[k % len(chains)].insert(1, idx)
    for idx in cl0_lo:
        chains.append([idx])
    rng.shuffle(chains)

    seasons = [dt.date(y, 11, 3) for y in range(2018, 2026)]
    by_season = [[] for _ in range(8)]
    for k, ch in enumerate(chains):
        by_season[k % 8].append(ch)

    scheduled = []
    for s_i, s_start in enumerate(seasons):
        s_chains = by_season[s_i]
        cur = s_start + dt.timedelta(days=int(rng.integers(1, 5)))
        n_c = len(s_chains)
        tot_intra = sum(7 * (len(ch) - 1) for ch in s_chains)
        gap_between = max(18, min(26, (152 - tot_intra) // max(1, n_c)))
        for ch_i, ch in enumerate(s_chains):
            if ch_i > 0:
                cur = cur + dt.timedelta(days=int(rng.integers(max(18, gap_between - 2), max(19, gap_between + 3))))
            for pos, orig_idx in enumerate(ch):
                if pos > 0:
                    cur = cur + dt.timedelta(days=int(rng.integers(5, 11)))
                scheduled.append((orig_idx, cur))
    scheduled.sort(key=lambda x: x[1])

    last_hi = None
    for orig_idx, s_dt in scheduled:
        derived_cl = 1 if (last_hi is not None and (s_dt - last_hi).days <= 14) else 0
        expected_cl = 1 if is_cl[orig_idx] >= 0.5 else 0
        assert derived_cl == expected_cl
        if surge_cm[orig_idx] >= 120.0:
            last_hi = s_dt
    return scheduled


def generate_pack():
    os.makedirs(TARGET_DIR, exist_ok=True)
    for stale in ("severe_cluster_claims_audit_2024_2026.csv", "cohort_2026_renewal_audit.tsv"):
        sp = os.path.join(TARGET_DIR, stale)
        if os.path.exists(sp):
            os.remove(sp)

    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 505)

    peril_subtypes = ["COASTAL_SURGE_INUNDATION", "FOUNDATION_SCOUR", "QUAY_WAVE_IMPACT", "STORM_ROOF_UPLIFT"]
    prop_types = ["DETACHED_COASTAL_DWELLING", "BOATHOUSE_MIXED_USE", "WHARF_COMMERCIAL", "MULTI_UNIT_HARBOR"]
    broker_offices = ["Bergen_Kystmegler", "Alesund_Sjoforsikring", "Haugesund_Megler", "Floro_Assuranse", "Molde_Kystforsikring"]

    # ------------------------------------------------------------------
    # D1 (storm_claims_loss_ledger_2019_2026.csv), D1b (storm_event_claims_register_2019_2026.csv),
    # and D4 (north_sea_storm_track_archive_2019_2026.csv)
    # ------------------------------------------------------------------
    d1_rows = []
    d1b_raw = []
    d4_rows = []
    claim_seq = 1

    for z_idx, z in enumerate(core.ZONES):
        zp = core.ZONE_PARAMS[z]
        st_data = world["s2_storms"][z]
        scheduled = _schedule_zone_storms(st_data["surge_cm"], st_data["is_cl"], rng)
        storm_day_set = set()

        for s_num, (orig_idx, s_dt) in enumerate(scheduled, start=1):
            yr = s_dt.year
            storm_id = f"NS-{yr}-{z_idx+1:02d}{s_num:03d}"
            surge_pk = float(st_data["surge_cm"][orig_idx])
            obs_loss = float(st_data["obs_loss"][orig_idx])

            use_leg_z = (yr < 2024) or (yr == 2024 and s_dt.month <= 2 and rng.random() < 0.25)
            z_code = zp["legacy_code"] if use_leg_z else z
            use_eu = (yr < 2024) or (yr == 2024 and s_dt.month <= 2)

            # Scale claim count naturally with storm severity so single-claim indemnity <= policy insured sum (~0.04..0.38 NOK M)
            n_claims = max(46, int(np.ceil(obs_loss / 0.145))) + int(rng.integers(0, 14))
            shares = rng.dirichlet(np.full(n_claims, 4.2))
            raw_losses = np.round(obs_loss * shares, 6)
            raw_losses[0] = round(obs_loss - float(np.sum(raw_losses[1:])), 6)

            tot_ded = 0.0
            for ci in range(n_claims):
                c_dt = s_dt + dt.timedelta(days=int(rng.integers(0, 7)))
                ded_v = round(float(rng.uniform(0.008, 0.026)), 4)
                tot_ded += ded_v
                d1_rows.append([
                    f"CLM-{claim_seq:06d}",
                    storm_id,
                    z_code,
                    _fmt_date(c_dt, use_eu),
                    peril_subtypes[int(rng.integers(0, len(peril_subtypes)))],
                    prop_types[int(rng.integers(0, len(prop_types)))],
                    f"{raw_losses[ci]:.6f}",
                    f"{ded_v:.4f}",
                ])
                claim_seq += 1

            close_dt = min(EXTRACT_DATE - dt.timedelta(days=5), s_dt + dt.timedelta(days=int(rng.integers(45, 115))))
            notice = "NOTIFIED_CAT_DESK" if obs_loss >= 12.0 else "INTERNAL_CLOSEOUT"
            d1b_raw.append((s_dt, storm_id, z_code, _fmt_date(s_dt, use_eu), close_dt.isoformat(), n_claims, round(tot_ded, 4), obs_loss, notice))

            # Asymmetric storm hydrograph (independent rise/decay lengths & surge-threshold storm tagging)
            pk_hr = int(rng.choice([0, 6, 12, 18]))
            peak_ts = dt.datetime(s_dt.year, s_dt.month, s_dt.day, pk_hr, 0)
            k_lo = -int(rng.integers(3, 7))
            k_hi = int(rng.integers(4, 9))
            tau_rise = float(rng.uniform(10.5, 15.5))
            tau_decay = float(rng.uniform(13.5, 21.0))
            p_min = max(948.0, 1011.0 - 0.22 * surge_pk + float(rng.normal(0.0, 1.8)))
            gust_pk = 18.0 + 0.12 * surge_pk + float(rng.normal(0.0, 1.1))
            for k_off in range(k_lo, k_hi + 1):
                ts = peak_ts + dt.timedelta(hours=6 * k_off)
                storm_day_set.add(ts.date())
                tau_h = tau_rise if k_off < 0 else tau_decay
                env = float(np.exp(-0.5 * ((k_off * 6.0) / tau_h) ** 2))
                if k_off == 0:
                    sg_v = surge_pk
                else:
                    sg_v = max(-15.0, min(surge_pk - 2.5, surge_pk * env + float(rng.normal(0.0, 2.4))))
                pres_v = 1012.5 - (1012.5 - p_min) * env + float(rng.normal(0.0, 0.7))
                gust_v = max(6.0, 9.5 + (gust_pk - 9.5) * env + float(rng.normal(0.0, 0.8)))
                ts_leg = (ts.year < 2024) or (ts.year == 2024 and ts.month <= 2 and use_leg_z)
                ts_eu = (ts.year < 2024) or (ts.year == 2024 and ts.month <= 2)
                tag_storm = storm_id if (abs(k_off) <= 2 or sg_v >= 46.0) else ""
                d4_rows.append((
                    (z_idx, ts),
                    [
                        zp["legacy_station"] if ts_leg else zp["station_code"],
                        _fmt_dt(ts, ts_eu),
                        f"{pres_v:.1f}",
                        f"{gust_v:.1f}",
                        f"{sg_v:.2f}",
                        tag_storm,
                    ],
                ))

        # Irregular continuous background synoptic tide-gauge blocks
        cur_bg = dt.date(2019, 1, 3) + dt.timedelta(days=int(rng.integers(0, 6)))
        used_bg_ts = set()
        while cur_bg <= dt.date(2026, 10, 22):
            n_steps = int(rng.integers(8, 28))
            span_d = (n_steps * 6) // 24 + 2
            if not any((cur_bg + dt.timedelta(days=dd)) in storm_day_set for dd in range(-2, span_d + 2)):
                use_leg_b = cur_bg.year < 2024
                st_code = zp["legacy_station"] if use_leg_b else zp["station_code"]
                use_eu = (cur_bg.year < 2024) or (cur_bg.year == 2024 and cur_bg.month <= 2)
                p_cur = float(rng.uniform(998.0, 1024.0))
                s_cur = float(rng.uniform(-12.0, 32.0))
                g_cur = float(rng.uniform(7.5, 16.5))
                start_hr = int(rng.choice([0, 6, 12, 18]))
                for h_step in range(n_steps):
                    ts = dt.datetime(cur_bg.year, cur_bg.month, cur_bg.day, start_hr, 0) + dt.timedelta(hours=6 * h_step)
                    if ts in used_bg_ts or ts.date() > dt.date(2026, 10, 29):
                        continue
                    used_bg_ts.add(ts)
                    p_cur = float(np.clip(0.84 * p_cur + 0.16 * 1013.0 + rng.normal(0.0, 2.2), 988.0, 1034.0))
                    s_cur = float(np.clip(0.76 * s_cur + 0.24 * (1013.0 - p_cur) * 1.4 + rng.normal(0.0, 4.5), -26.0, 64.0))
                    g_cur = float(np.clip(0.75 * g_cur + 0.25 * max(7.0, (1018.0 - p_cur) * 0.45 + 7.5) + rng.normal(0.0, 1.3), 4.0, 24.0))
                    d4_rows.append((
                        (z_idx, ts),
                        [
                            st_code,
                            _fmt_dt(ts, use_eu),
                            f"{p_cur:.1f}",
                            f"{g_cur:.1f}",
                            f"{s_cur:.2f}",
                            "",
                        ],
                    ))
            cur_bg += dt.timedelta(days=int(rng.integers(7, 19)))

    d4_rows.sort(key=lambda t: t[0])
    d4_out = []
    seen_st_ts = set()
    for (z_idx, ts), payload in d4_rows:
        if (z_idx, ts) in seen_st_ts:
            continue
        seen_st_ts.add((z_idx, ts))
        d4_out.append([f"MET-{len(d4_out) + 1:06d}"] + payload)

    with open(os.path.join(TARGET_DIR, "storm_claims_loss_ledger_2019_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "claim_id", "storm_id", "zone_code", "claim_date",
            "peril_subtype", "insured_property_type", "paid_loss_nok_m", "deductible_applied_nok_m",
        ])
        w.writerows(d1_rows)

    with open(os.path.join(TARGET_DIR, "north_sea_storm_track_archive_2019_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "observation_id", "station_code", "observation_datetime",
            "barometric_pressure_hpa", "wind_gust_ms", "coastal_surge_cm", "storm_id",
        ])
        w.writerows(d4_out)

    # D1b: storm_event_claims_register_2019_2026.csv (all 526 closed storms, sorted chronologically!)
    d1b_raw.sort(key=lambda r: (r[0], r[1]))
    d1b_rows = [
        [f"EVR-{i:04d}", r[1], r[2], r[3], r[4], r[5], f"{r[6]:.4f}", f"{r[7]:.4f}", r[8]]
        for i, r in enumerate(d1b_raw, start=1)
    ]
    with open(os.path.join(TARGET_DIR, "storm_event_claims_register_2019_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "event_register_id", "storm_id", "zone_code", "event_start_date", "event_close_date",
            "claim_count", "total_deductibles_nok_m", "total_paid_indemnity_nok_m", "reinsurance_notice_status",
        ])
        w.writerows(d1b_rows)

    # ------------------------------------------------------------------
    # D3: policy_renewal_endorsement_schedule_2024_2027.csv (continuous elevations 0.65..3.48 / 3.52..13.80)
    # ------------------------------------------------------------------
    d3_rows = []
    pol_seq = 1
    for z in core.ZONES:
        zp = core.ZONE_PARAMS[z]
        r_d = world["s1_renewed"][z]
        p_d = world["s1_pending"][z]

        n_ren = len(r_d["v_age"])
        for i in range(n_ren):
            off_d = int(round(i * (1014.0 / max(1, n_ren)))) + int(rng.integers(0, 6))
            ren_dt = min(dt.date(2026, 10, 24), dt.date(2024, 1, 8) + dt.timedelta(days=off_d))
            v_days = max(180, int(round(float(r_d["v_age"][i]) * 365.25)))
            prior_dt = ren_dt - dt.timedelta(days=v_days)
            low_f = r_d["low_el"][i] >= 0.5
            elev_m = float(rng.uniform(0.65, 3.48)) if low_f else float(rng.uniform(3.52, 13.80))
            exp_m = float(rng.uniform(0.18, 0.56))
            ren_m = exp_m * (1.0 + float(r_d["uplift_pct"][i]))
            use_leg = (ren_dt.year == 2024 and ren_dt.month <= 4)
            z_code = zp["legacy_code"] if use_leg else z
            use_eu = (ren_dt.year == 2024 and ren_dt.month <= 4)
            d3_rows.append([
                f"END-{pol_seq:06d}",
                f"POL-{z[:3]}-{pol_seq:05d}",
                z_code,
                "RENEWED",
                _fmt_date(prior_dt, use_eu),
                _fmt_date(ren_dt, use_eu),
                f"{elev_m:.2f}",
                f"{exp_m:.6f}",
                f"{ren_m:.6f}",
            ])
            pol_seq += 1

        n_p = len(p_d["is_pend"])
        for i in range(n_p):
            is_p = p_d["is_pend"][i] >= 0.5
            low_f = p_d["low_el"][i] >= 0.5
            elev_m = float(rng.uniform(0.66, 3.48)) if low_f else float(rng.uniform(3.52, 13.60))
            exp_m = float(p_d["exp_nok"][i])
            if is_p:
                sched_dt = dt.date(2027, 1, 5) + dt.timedelta(days=int(rng.integers(0, 290)))
                v_days = max(365, int(round(float(p_d["v_age"][i]) * 365.25)))
                prior_dt = sched_dt - dt.timedelta(days=v_days)
                d3_rows.append([
                    f"END-{pol_seq:06d}",
                    f"POL-{z[:3]}-{pol_seq:05d}",
                    z,
                    "PENDING_2027",
                    prior_dt.isoformat(),
                    sched_dt.isoformat(),
                    f"{elev_m:.2f}",
                    f"{exp_m:.6f}",
                    "",
                ])
            else:
                ren_dt = dt.date(2028, 3, 1) + dt.timedelta(days=int(rng.integers(0, 240)))
                prior_dt = dt.date(2025, 4, 1) + dt.timedelta(days=int(rng.integers(0, 480)))
                d3_rows.append([
                    f"END-{pol_seq:06d}",
                    f"POL-{z[:3]}-{pol_seq:05d}",
                    z,
                    "CURRENT_2026",
                    prior_dt.isoformat(),
                    ren_dt.isoformat(),
                    f"{elev_m:.2f}",
                    f"{exp_m:.6f}",
                    "",
                ])
            pol_seq += 1

        for _ in range(int(rng.integers(19, 27))):
            sd = dt.date(2025, 1, 15) + dt.timedelta(days=int(rng.integers(0, 620)))
            pd = sd - dt.timedelta(days=int(rng.integers(400, 1200)))
            em = float(rng.uniform(0.18, 0.55))
            d3_rows.append([
                f"END-{pol_seq:06d}",
                f"POL-{z[:3]}-{pol_seq:05d}",
                z,
                "SUPERSEDED",
                pd.isoformat(),
                sd.isoformat(),
                f"{float(rng.uniform(1.1, 11.5)):.2f}",
                f"{em:.6f}",
                f"{em * float(rng.uniform(1.05, 1.35)):.6f}",
            ])
            pol_seq += 1

    with open(os.path.join(TARGET_DIR, "policy_renewal_endorsement_schedule_2024_2027.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "endorsement_id", "policy_number", "zone_code", "endorsement_status",
            "prior_valuation_date", "renewal_effective_date", "parcel_elevation_m_nn2000",
            "expiring_exposure_nok_m", "renewed_exposure_nok_m",
        ])
        w.writerows(d3_rows)

    # ------------------------------------------------------------------
    # D3b: broker_renewal_bordereau_2026.tsv (authentic broker-placed renewals, sorted chronologically!)
    # ------------------------------------------------------------------
    d3b_raw = []
    brk_seq = 1
    for z in core.ZONES:
        f1 = world["s1_f1_2026"][z]
        zp = core.ZONE_PARAMS[z]
        n_a = len(f1["v_age"])
        tot_exp = float(np.sum(f1["exp_nok"]))
        raw_e = rng.uniform(0.15, 0.58, size=n_a)
        exp_vec = raw_e * (tot_exp / float(np.sum(raw_e)))
        v_clean = np.where(f1["v_age"] <= 1.03, rng.uniform(1.06, 1.85, size=n_a), f1["v_age"])
        for i in range(n_a):
            ren_dt = dt.date(2026, 2, 1) + dt.timedelta(days=int(rng.integers(0, 250)))
            v_days = int(round(float(v_clean[i]) * 365.25))
            prior_dt = ren_dt - dt.timedelta(days=v_days)
            v_eff = (ren_dt - prior_dt).days / 365.25
            low_f = f1["low_el"][i] >= 0.5
            elev_m = float(rng.uniform(0.68, 3.48)) if low_f else float(rng.uniform(3.52, 12.90))
            exp_m = float(exp_vec[i])
            u_rate = max(0.02, zp["cpi_uplift_per_yr"] * v_eff + zp["ded_reset_mult"] * (1.0 if low_f else 0.0) + float(rng.normal(0.0, 0.028)))
            ren_m = exp_m * (1.0 + u_rate)
            brok = broker_offices[int(rng.integers(0, len(broker_offices)))]
            pcls = prop_types[int(rng.integers(0, len(prop_types)))]
            d3b_raw.append((
                ren_dt,
                f"BRK-2026-{brk_seq:05d}",
                brok, z, pcls, prior_dt.isoformat(), ren_dt.isoformat(),
                f"{elev_m:.2f}", f"{exp_m:.6f}", f"{ren_m:.6f}",
            ))
            brk_seq += 1
    d3b_raw.sort(key=lambda r: (r[0], r[1]))
    d3b_rows = [[f"BDR26-{i:05d}"] + list(r[1:]) for i, r in enumerate(d3b_raw, start=1)]
    with open(os.path.join(TARGET_DIR, "broker_renewal_bordereau_2026.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "bordereau_ref", "policy_number", "broker_office", "zone_code", "property_class",
            "prior_valuation_date", "renewal_effective_date", "parcel_elevation_m_nn2000",
            "expiring_exposure_nok_m", "bound_renewal_exposure_nok_m",
        ])
        w.writerows(d3b_rows)

    # ------------------------------------------------------------------
    # D2: aggregate_treaty_bordereau_2019_2026.csv (natural varied seasonal arrival order per winter!)
    # ------------------------------------------------------------------
    d2_rows = []
    brd_seq = 1
    for s in world["s3_hist_seasons"]:
        yr = s["year"]
        season_start = dt.date(yr - 1, 11, 1)
        evs = list(s["events"])
        # Assign 21 distinct varied winter calendar dates across Nov 5 .. Mar 24, shuffled across zones each season!
        day_slots = sorted(rng.choice(np.arange(4, 144), size=len(evs), replace=False).tolist())
        perm = rng.permutation(len(evs))
        dated_evs = [(day_slots[k], evs[int(perm[k])]) for k in range(len(evs))]
        dated_evs.sort(key=lambda x: x[0])

        cum_g, rem_l = 0.0, core.TREATY_AGG_LIMIT
        for d_i, e in dated_evs:
            z = e["zone"]
            zp = core.ZONE_PARAMS[z]
            ev_dt = season_start + dt.timedelta(days=int(d_i))
            g = round(float(e["gross"]), 4)
            att = max(0.0, g - max(0.0, core.TREATY_AGG_DED - cum_g))
            rec_exact = min(rem_l, att, g)
            if rec_exact > 0.5:
                comm = float(rng.uniform(0.0, min(0.18, 0.012 * rec_exact)))
                r_adj = round(max(0.0, rec_exact - comm), 4)
            else:
                r_adj = 0.0
            assert 0.0 <= r_adj <= g + 1e-9
            cum_g = round(cum_g + g, 4)
            rem_l = max(0.0, rem_l - rec_exact)
            use_leg = ev_dt < dt.date(2024, 1, 1)
            z_code = zp["legacy_code"] if use_leg else z
            d2_rows.append([
                f"TRB-{yr}-{brd_seq:04d}",
                f"WINTER-{yr}",
                _fmt_date(ev_dt, use_leg),
                z_code,
                f"{g:.4f}",
                f"{cum_g:.4f}",
                f"{r_adj:.4f}",
            ])
            brd_seq += 1

    with open(os.path.join(TARGET_DIR, "aggregate_treaty_bordereau_2019_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "bordereau_id", "treaty_season", "event_date", "zone_code",
            "event_gross_loss_nok_m", "cumulative_season_gross_nok_m", "ceded_treaty_recovery_nok_m",
        ])
        w.writerows(d2_rows)

    # ------------------------------------------------------------------
    # D5: statutory_2027_winter_storm_scenario.csv (21 seasonal storm events)
    # ------------------------------------------------------------------
    d5_rows = []
    sc_list = []
    for z in core.ZONES:
        zp = core.ZONE_PARAMS[z]
        for idx_e, ((sg_cm, cl_flag), (d_base, g_base)) in enumerate(zip(zp["design_storms"], zp["stress_gross_events"]), start=1):
            ev_dt = SCENARIO_SEASON_START + dt.timedelta(days=int(d_base))
            sc_list.append((ev_dt, z, zp["station_code"], idx_e, sg_cm, g_base))
    sc_list.sort(key=lambda x: (x[0], x[1]))
    for i, (ev_dt, z, st_c, idx_e, sg_cm, g_base) in enumerate(sc_list, start=1):
        d5_rows.append([
            f"SC2027-{i:02d}",
            z,
            st_c,
            ev_dt.isoformat(),
            f"{sg_cm:.1f}",
            f"{g_base:.2f}",
        ])
    with open(os.path.join(TARGET_DIR, "statutory_2027_winter_storm_scenario.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "scenario_event_id", "zone_code", "station_code",
            "scenario_date", "peak_surge_cm", "treaty_stress_gross_nok_m",
        ])
        w.writerows(d5_rows)

    # ------------------------------------------------------------------
    # D6: coastal_zone_underwriting_register.xlsx (3 tabs, ALPHABETICAL zone order, postprocess scrubbed)
    # ------------------------------------------------------------------
    wb = Workbook()
    hf = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    hfill = PatternFill("solid", fgColor="1F4E79")
    bf = Font(name="Calibri", size=10)

    ws1 = wb.active
    ws1.title = "Zone_Capital_Register"
    hdr1 = [
        "zone_code", "zone_name", "station_code", "register_status", "effective_year",
        "allocated_capital_nok_m", "base_exposure_loss_nok_m", "active_policy_count",
        "coastal_exposure_band",
    ]
    ws1.append(hdr1)
    for c_i in range(1, len(hdr1) + 1):
        cell = ws1.cell(1, c_i)
        cell.font = hf
        cell.fill = hfill
        cell.alignment = Alignment(horizontal="center")

    for z in DISPLAY_ZONES:
        zp = core.ZONE_PARAMS[z]
        band_lbl = "OUTER_COAST" if zp["winter_order"] <= 3 else ("MID_FJORD" if zp["winter_order"] <= 5 else "INNER_FJORD")
        ws1.append([
            z, zp["zone_name"], zp["station_code"], "ACTIVE", 2027,
            zp["alloc_cap"], zp["base_loss"], zp["n_pol"], band_lbl,
        ])
    draft_deltas = [
        ("BERGEN-S", (18.0, -3.4, -27)),
        ("HARD-FJORD", (8.5, 1.2, -9)),
        ("SOGN-YTRE", (11.5, -1.8, -14)),
        ("SUNN-KYST", (13.0, -2.1, -21)),
    ]
    for z, (dcap, dloss, dpol) in draft_deltas:
        zp = core.ZONE_PARAMS[z]
        ws1.append([
            z, zp["zone_name"], zp["station_code"], "DRAFT_2026", 2026,
            round(zp["alloc_cap"] + dcap, 1), round(zp["base_loss"] + dloss, 1), zp["n_pol"] + dpol, "DRAFT_REVIEW",
        ])

    ws2 = wb.create_sheet("Zone_Station_Crosswalk")
    hdr2 = ["legacy_zone_code", "canonical_zone_code", "legacy_station_code", "canonical_station_code", "cutover_date"]
    ws2.append(hdr2)
    for c_i in range(1, len(hdr2) + 1):
        cell = ws2.cell(1, c_i)
        cell.font = hf
        cell.fill = hfill
    for z in DISPLAY_ZONES:
        zp = core.ZONE_PARAMS[z]
        ws2.append([zp["legacy_code"], z, zp["legacy_station"], zp["station_code"], "2024-01-01"])

    ws3 = wb.create_sheet("Treaty_Layer_Schedule")
    hdr3 = [
        "treaty_program_id", "treaty_year", "status", "annual_aggregate_deductible_nok_m",
        "regional_aggregate_limit_nok_m", "attachment_basis", "reinstatements",
    ]
    ws3.append(hdr3)
    for c_i in range(1, len(hdr3) + 1):
        cell = ws3.cell(1, c_i)
        cell.font = hf
        cell.fill = hfill
    for yr in range(2019, 2028):
        ws3.append([
            f"VKF-AGG-CAT-{yr}", yr, "ACTIVE" if yr == 2027 else "HISTORICAL",
            core.TREATY_AGG_DED, core.TREATY_AGG_LIMIT, "CHRONOLOGICAL_OCCURRENCE", 0,
        ])

    for ws in (ws1, ws2, ws3):
        for r_i in range(2, ws.max_row + 1):
            for c_i in range(1, ws.max_column + 1):
                ws.cell(r_i, c_i).font = bf
        for col in ws.columns:
            mx_l = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(34, mx_l + 4)

    reg_path = os.path.join(TARGET_DIR, "coastal_zone_underwriting_register.xlsx")
    wb.save(reg_path)
    postprocess.normalize_ooxml(
        reg_path,
        "Ingrid Haugen",
        "Ingrid Haugen",
        "2026-10-22T08:15:00Z",
        "2026-10-29T13:20:00Z",
        title="Vestland Kystgjensidig Coastal Underwriting Register 2027",
        excel=True,
        company="Vestland Kystgjensidig Forsikring",
    )

    # ------------------------------------------------------------------
    # 3 Authentic Unlabelled Distractors
    # ------------------------------------------------------------------
    marinas = ["Bergen_Marina", "Stavanger_Gjestehavn", "Alesund_Brosundet", "Molde_Batforening", "Floro_Smabathavn"]
    month_wt = [0.22, 0.25, 0.45, 0.95, 1.85, 2.40, 2.55, 1.95, 0.85, 0.42]
    m_rows = []
    for m_i in range(1, 11):
        for mr in marinas:
            cnt = int(round(28 * month_wt[m_i - 1] * rng.uniform(0.84, 1.18)))
            prem = round(cnt * float(rng.uniform(4.2, 6.8)), 1)
            m_rows.append([f"2026-{m_i:02d}", mr, cnt, prem, int(round(cnt * rng.uniform(0.02, 0.06)))])
    with open(os.path.join(TARGET_DIR, "pleasure_craft_marina_renewals_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month", "marina_hub", "renewed_vessels", "written_premium_nok_k", "minor_docking_claims"])
        w.writerows(m_rows)

    aq_sites = ["Austevoll_Fjord", "Bremanger_Syd", "Solund_Vest", "Smola_Nord", "Karmoy_Ytre", "Stord_Sund"]
    aq_rows = []
    for idx_a in range(1, 95):
        dt_a = dt.date(2026, 1, 12) + dt.timedelta(days=int(rng.integers(0, 285)))
        aq_rows.append([
            f"AQ-2026-{idx_a:04d}",
            aq_sites[int(rng.integers(0, len(aq_sites)))],
            dt_a.isoformat(),
            int(rng.integers(6, 15)),
            round(float(rng.uniform(86.0, 99.2)), 1),
            "COMPLIANT" if rng.random() > 0.08 else "FOLLOW_UP",
        ])
    with open(os.path.join(TARGET_DIR, "aquaculture_netpen_inspections_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["inspection_id", "aquaculture_site", "inspection_date", "cage_count", "mooring_score_pct", "audit_status"])
        w.writerows(aq_rows)

    fw_districts = ["Voss_Inland", "Luster_Valley", "Sunnylven_Timber", "Etne_Ridge", "Rauma_Pine"]
    fw_wt = [0.05, 0.05, 0.12, 0.35, 0.90, 1.85, 2.35, 2.10, 0.65, 0.20]
    fw_payload = {
        "reporting_year": 2026,
        "extract_as_of": "2026-10-18",
        "coverage_class": "inland_timber_firewatch_mutual",
        "monthly_patrols": [
            {
                "month": f"2026-{m:02d}",
                "district": dist,
                "air_patrol_hours": round(float(14.0 * fw_wt[m - 1] * rng.uniform(0.8, 1.25)), 1),
                "dry_index_avg": round(float(18.0 + 38.0 * (fw_wt[m - 1] / 2.35) + rng.normal(0.0, 3.0)), 1),
                "brush_alerts": int(rng.poisson(max(0.1, 1.8 * fw_wt[m - 1]))),
            }
            for m in range(1, 11)
            for dist in fw_districts
        ],
    }
    with open(os.path.join(TARGET_DIR, "inland_forestry_firewatch_2026.json"), "w", encoding="utf-8") as f:
        json.dump(fw_payload, f, indent=2)

    print(
        f"Generated Pass 3 ag_task10 pack: D1={len(d1_rows)}, D1b={len(d1b_rows)}, D2={len(d2_rows)}, "
        f"D3={len(d3_rows)}, D3b={len(d3b_rows)}, D4={len(d4_out)}, D5={len(d5_rows)}, D6=3 tabs + 3 distractors."
    )


if __name__ == "__main__":
    generate_pack()
