#!/usr/bin/env python3
"""
task22/generator/world.py
=========================
Deterministic process simulator for Rete Elettrica Padana S.p.A. (Architecture 9, Northern Italy
20 kV DSO, 2028 ARERA TIQE Standby Restoration Readiness).

Directly mirrors task22/generator/core.py (seed 22902) stochastic streams so that every row of
every shipped CSV derives from core.py's exact underlying event realizations, with bit-for-bit
agreement on cell aggregates, linked pairs, FPI conflicts, RTU heartbeat sequences, FLISR lockouts,
and underground OMS/desk/2G-AMI records, plus realistic Layer 1 operational mess and two unlabelled
operational distractors.
"""
import datetime as dt
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

SEED = 22902
ORG = "Rete Elettrica Padana S.p.A."
AS_OF = "2027-03-15"

AREAS = list(core.AREAS)  # ["Bergamo", "Brescia", "Modena", "Novara", "Verona"]
AREA_PREFIX = {
    "Bergamo": "BG",
    "Brescia": "BS",
    "Modena": "MO",
    "Novara": "NO",
    "Verona": "VR",
}

# Personas registered in .claude/skills/fingerprint/cards/task22.json (guard.py names --geo Italy --seed 22901)
PEOPLE = {
    "planning": "Gemma Salgari",
    "overhead": "Beatrice Bresciani",
    "scada": "Donatella Cimarosa",
    "metering": "Enzo Rossetti",
    "reporting": "Luca Paganini",
}

FILES = {
    "circular": "rete_padana_2028_reliability_circular.pdf",
    "plan": "operating_plan_2028.csv",
    "call_tickets": "call_center_tickets_2023_2026.csv",
    "crew_orders": "crew_dispatch_tickets_2023_2026.csv",
    "linkage": "legacy_overhead_linkage_2023_2026.csv",
    "fpi_log": "substation_fpi_phase_log_2023_2026.csv",
    "feeder_reg": "feeder_automation_register.csv",
    "rtu_log": "rtu_heartbeat_log_2025_2026.csv",
    "flisr_hist": "flisr_fault_history_2025_2026.csv",
    "ug_oms": "underground_oms_provisional_2023_2026.csv",
    "desk_audit": "desk_audit_reconciliations_2023_2026.csv",
    "ami_blind": "ami_blind_verification_2023_2026.csv",
    "dist_sf6": "substation_sf6_gas_inventory_2026.csv",
    "dist_fleet": "fleet_aerial_bucket_inspections_2026.csv",
}

DISTRACTOR_FILES = [FILES["dist_sf6"], FILES["dist_fleet"]]

GOLDEN_FILES = {
    "csv": "rete_padana_2028_readiness_tiers.csv",
    "xlsx": "rete_padana_2028_reliability_workbook.xlsx",
}

UTC = dt.timezone.utc

# Distinct issuer export timestamps strictly <= as_of (2027-03-15) and strictly after contained data dates
EXPORTED = {
    FILES["dist_sf6"]:     dt.datetime(2027, 1, 28, 16,  4, 17, tzinfo=UTC),
    FILES["dist_fleet"]:   dt.datetime(2027, 2, 11,  9, 53, 28, tzinfo=UTC),
    FILES["plan"]:         dt.datetime(2027, 2, 19, 10, 24, 11, tzinfo=UTC),
    FILES["feeder_reg"]:   dt.datetime(2027, 2, 20, 14, 15, 53, tzinfo=UTC),
    FILES["call_tickets"]: dt.datetime(2027, 2, 23,  6, 14, 38, tzinfo=UTC),
    FILES["crew_orders"]:  dt.datetime(2027, 2, 24,  7, 41, 12, tzinfo=UTC),
    FILES["linkage"]:      dt.datetime(2027, 2, 25, 18,  5, 49, tzinfo=UTC),
    FILES["fpi_log"]:      dt.datetime(2027, 2, 26,  9, 32,  7, tzinfo=UTC),
    FILES["rtu_log"]:      dt.datetime(2027, 2, 27,  4, 50, 19, tzinfo=UTC),
    FILES["flisr_hist"]:   dt.datetime(2027, 2, 28, 11, 18, 44, tzinfo=UTC),
    FILES["ug_oms"]:       dt.datetime(2027, 3,  1,  8, 27,  5, tzinfo=UTC),
    FILES["desk_audit"]:   dt.datetime(2027, 3,  2, 15,  9, 33, tzinfo=UTC),
    FILES["ami_blind"]:    dt.datetime(2027, 3,  4, 12, 46, 51, tzinfo=UTC),
    FILES["circular"]:     dt.datetime(2027, 3,  8, 11, 42, 18, tzinfo=UTC),
}

CIRCULAR_CREATED = dt.datetime(2027, 3, 8, 9, 14, 22, tzinfo=UTC)
CIRCULAR_MODIFIED = EXPORTED[FILES["circular"]]

CAUSE_CODES = ["WIND_TREE", "ICE_SLEET", "EQUIP_FAIL", "BIRD_CONTACT", "THIRD_PARTY", "LIGHTNING"]
PHASE_NAMES = ["L1", "L2", "L3"]
FEEDER_TIERS = ["URBAN_RING", "SUBURBAN_TIE", "ALPINE_RADIAL"]
CABLE_CLASSES = ["XLPE_20KV", "PAPER_OIL_20KV", "RMU_SWITCHGEAR"]
MODEM_VENDORS = ["SEL_ITALIA", "ABB_RTU560", "SIEMENS_SICAM", "SCHNEIDER_T300"]

DEPOTS_BY_AREA = {
    "Bergamo": ["BG_DALMINE", "BG_CLUSONE"],
    "Brescia": ["BS_BRENO", "BS_DESENZANO"],
    "Modena": ["MO_CARPI", "MO_SASSUOLO"],
    "Novara": ["NO_BORGOMANERO", "NO_ARONA"],
    "Verona": ["VR_LEGNAGO", "VR_BUSSOLENGO"],
}

# Areas whose provincial legacy ERP exports DD/MM/YYYY calendar strings
ITALIAN_DATE_AREAS = {"Modena", "Novara"}

BASE_DATE_2023 = dt.date(2023, 1, 1)
RTU_START_UTC = dt.datetime(2025, 11, 28, 6, 0, 0, tzinfo=UTC)  # 540 polls in 2025 + 540 polls in 2026 = 1,080 contiguous 1.5h polls


def _irregular_ids(prefix, n, rng, start=100, step_lo=1, step_hi=9, width=6):
    """Generate strictly increasing irregular-step structured identifiers (never constant-step)."""
    steps = rng.integers(step_lo, step_hi + 1, size=n)
    nums = start + np.cumsum(steps)
    return [f"{prefix}_{int(v):0{width}d}" for v in nums]


def _format_date(d, area):
    if area in ITALIAN_DATE_AREAS:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d")


def _drift_area(area, rng, prob=0.032):
    """Apply harmless Layer 1 whitespace or case drift to area string."""
    if rng.random() >= prob:
        return area
    choice = int(rng.integers(0, 4))
    if choice == 0:
        return f" {area} "
    if choice == 1:
        return area.upper()
    if choice == 2:
        return area.lower()
    return f"{area} "


def _inject_exact_duplicates(df, rng, rate):
    """Inject exact row duplicates (100% identical rows so dedup before or after normalization is invariant)."""
    n = len(df)
    k = max(1, int(round(n * rate)))
    idx = rng.choice(n, size=k, replace=False)
    dup_df = df.iloc[idx].copy()
    return pd.concat([df, dup_df], ignore_index=True)


def _simulate_step1_records(seed=SEED):
    """Mirror core.simulate_step1(seed*10+1) exactly while retaining row-level Feed A, Feed B, linkage, and FPI logs."""
    rng = np.random.default_rng(seed * 10 + 1)
    aux_rng = np.random.default_rng(seed * 100 + 11)

    p_sec_calm = np.array([0.17, 0.17, 0.17, 0.17, 0.16, 0.16])
    p_cls_calm = np.array([0.14, 0.18, 0.36, 0.32])
    p_cau_calm = np.array([0.12, 0.16, 0.16, 0.18, 0.19, 0.19])
    p_cls_storm = np.array([0.62, 0.30, 0.05, 0.03])
    p_cau_storm = np.array([0.60, 0.28, 0.07, 0.02, 0.02, 0.01])

    day_year = np.zeros(core.N_DAYS_S1, dtype=int)
    day_year[365:731] = 1
    day_year[731:1096] = 2
    day_year[1096:] = 3

    call_rows = []
    crew_rows = []
    link_rows = []
    fpi_rows = []

    cell_check = []
    pair_check = []

    tkt_seq = 140
    ord_seq = 210
    lnk_seq = 115
    fpi_seq = 108

    for a_idx, area in enumerate(AREAS):
        p = core.S1_PARAMS[area]
        pi_ph = core.PHASE_PROBS[a_idx]
        apfx = AREA_PREFIX[area]
        depots = DEPOTS_BY_AREA[area]

        is_storm_day = rng.random(core.N_DAYS_S1) < p["p_storm"]
        active_storm_sec = rng.integers(0, 2, size=core.N_DAYS_S1)

        for d in range(core.N_DAYS_S1):
            yr = int(day_year[d])
            cal_date = BASE_DATE_2023 + dt.timedelta(days=d)
            yr_tag = str(cal_date.year)[2:]
            storm = bool(is_storm_day[d])
            lam_d = p["lam_storm"] if storm else p["lam_calm"]
            n_ev = int(rng.poisson(lam_d))
            if n_ev == 0:
                continue

            if storm:
                p_sec = np.full(core.N_SECTORS, 0.10 / (core.N_SECTORS - 1))
                p_sec[active_storm_sec[d]] = 0.90
                secs = rng.choice(core.N_SECTORS, size=n_ev, p=p_sec)
                clss = rng.choice(core.N_CLASSES, size=n_ev, p=p_cls_storm)
                caus = rng.choice(core.N_CAUSES, size=n_ev, p=p_cau_storm)
                w_ab = p["w_ab_storm"]
                cmi_med = p["base_cmi"] * p["storm_cmi_mult"]
            else:
                secs = rng.choice(core.N_SECTORS, size=n_ev, p=p_sec_calm)
                clss = rng.choice(core.N_CLASSES, size=n_ev, p=p_cls_calm)
                caus = rng.choice(core.N_CAUSES, size=n_ev, p=p_cau_calm)
                w_ab = p["w_ab_calm"]
                cmi_med = p["base_cmi"]

            w_a = 0.5 * (1.0 - w_ab)
            w_b = 1.0 - w_ab - w_a
            chan = rng.choice(3, size=n_ev, p=[w_ab, w_a, w_b])
            cmi_true = cmi_med * np.exp(rng.normal(0.0, 0.34, size=n_ev))
            cmi_a_noise = cmi_true * np.exp(rng.normal(0.0, 0.025, size=n_ev))
            cmi_b_noise = cmi_true * np.exp(rng.normal(0.0, 0.025, size=n_ev))

            phases = rng.choice(3, size=n_ev, p=pi_ph)
            has_fpi = rng.random(n_ev) < core.FPI_COV_BY_CLASS[clss]

            day_tot_tickets = int(np.sum(chan == 0) * 2 + np.sum(chan != 0))
            keys = secs * (core.N_CLASSES * core.N_CAUSES) + clss * core.N_CAUSES + caus

            for uk in np.unique(keys):
                idx = np.where(keys == uk)[0]
                sec_k = int(secs[idx[0]])
                cls_k = int(clss[idx[0]])
                cau_k = int(caus[idx[0]])
                sec_str = f"SEC_{apfx}_{sec_k + 1:02d}"
                cls_str = core.FEEDER_CLASSES[cls_k]
                cau_str = CAUSE_CODES[cau_k]

                idx_both = idx[chan[idx] == 0]
                idx_a = idx[chan[idx] == 1]
                idx_b = idx[chan[idx] == 2]

                n_both = len(idx_both)
                n_a_only = len(idx_a)
                n_b_only = len(idx_b)
                n_A = n_both + n_a_only
                n_B = n_both + n_b_only
                m_linked = min(n_A, n_B)
                m_false = min(n_a_only, n_b_only)

                cell_check.append((a_idx, yr, d, sec_k, cls_k, cau_k, n_A, n_B, m_linked, m_false))

                # Assign Feed A ticket IDs
                ev_tkt_id = {}
                for ev in np.concatenate([idx_both, idx_a]):
                    tkt_seq += int(aux_rng.integers(1, 8))
                    tid = f"TKT_{yr_tag}_{tkt_seq:06d}"
                    ev_tkt_id[int(ev)] = tid
                    cmi_val = round(float(cmi_a_noise[ev]), 2)
                    callers = int(max(1, aux_rng.poisson(max(1.2, cmi_val / 320.0))))
                    call_rows.append({
                        "ticket_id": tid,
                        "area": area,
                        "event_date": _format_date(cal_date, area),
                        "substation_sector": sec_str,
                        "feeder_class": cls_str,
                        "cause_code": cau_str,
                        "ticket_cmi": cmi_val,
                        "caller_count": callers,
                        "record_status": "VALID",
                        "export_batch": f"CC_EXP_{cal_date.year}Q{(cal_date.month - 1) // 3 + 1}",
                    })

                # Assign Feed B crew order IDs
                ev_ord_id = {}
                for ev in np.concatenate([idx_both, idx_b]):
                    ord_seq += int(aux_rng.integers(1, 8))
                    oid = f"ORD_{yr_tag}_{ord_seq:06d}"
                    ev_ord_id[int(ev)] = oid
                    cmi_val = round(float(cmi_b_noise[ev]), 2)
                    crew_rows.append({
                        "order_id": oid,
                        "area": area,
                        "event_date": _format_date(cal_date, area),
                        "substation_sector": sec_str,
                        "feeder_class": cls_str,
                        "cause_code": cau_str,
                        "crew_cmi": cmi_val,
                        "repaired_phase": PHASE_NAMES[int(phases[ev])],
                        "dispatch_depot": depots[sec_k % len(depots)],
                        "record_status": "VALID",
                        "export_batch": f"WO_EXP_{cal_date.year}Q{(cal_date.month - 1) // 3 + 1}",
                    })

                if m_linked > 0:
                    # True matches
                    for ev in idx_both:
                        fpi_flag = bool(has_fpi[ev])
                        conflict = (1 if (rng.random() < core.E0_PHASE_NOISE) else 0) if fpi_flag else -1
                        pair_check.append((a_idx, yr, d, cls_k, n_A + n_B, day_tot_tickets, m_linked, 1 if fpi_flag else 0, conflict, 0))
                        lnk_seq += int(aux_rng.integers(1, 8))
                        lid = f"LNK_{yr_tag}_{lnk_seq:06d}"
                        tid = ev_tkt_id[int(ev)]
                        oid = ev_ord_id[int(ev)]
                        link_rows.append({
                            "link_id": lid,
                            "ticket_id": tid,
                            "order_id": oid,
                            "area": area,
                            "event_date": _format_date(cal_date, area),
                            "substation_sector": sec_str,
                            "feeder_class": cls_str,
                            "cause_code": cau_str,
                            "match_rule": "KEY4_EXACT",
                            "export_batch": f"ETL_LNK_{cal_date.year}",
                        })
                        if fpi_flag:
                            crew_ph = int(phases[ev])
                            if conflict == 1:
                                fpi_ph = (crew_ph + int(aux_rng.integers(1, 3))) % 3
                            else:
                                fpi_ph = crew_ph
                            fpi_seq += int(aux_rng.integers(1, 9))
                            fpi_rows.append({
                                "fpi_log_id": f"FPI_{yr_tag}_{fpi_seq:06d}",
                                "ticket_id": tid,
                                "area": area,
                                "event_date": _format_date(cal_date, area),
                                "substation_sector": sec_str,
                                "feeder_class": cls_str,
                                "fpi_phase": PHASE_NAMES[fpi_ph],
                                "fault_current_a": round(float(np.clip(aux_rng.lognormal(np.log(615.0), 0.34), 140.0, 2450.0)), 1),
                                "record_status": "VALID",
                                "export_batch": f"SCADA_FPI_{cal_date.year}",
                            })

                    # Coincidental false merges
                    for j_f in range(m_false):
                        ev_a = idx_a[j_f]
                        ev_b = idx_b[j_f]
                        fpi_flag = bool(has_fpi[ev_a])
                        if fpi_flag:
                            ph_a = int(phases[ev_a])
                            if rng.random() < core.E0_PHASE_NOISE:
                                ph_a = (ph_a + int(rng.integers(1, 3))) % 3
                            conflict = 1 if (ph_a != int(phases[ev_b])) else 0
                        else:
                            ph_a = -1
                            conflict = -1
                        pair_check.append((a_idx, yr, d, cls_k, n_A + n_B, day_tot_tickets, m_linked, 1 if fpi_flag else 0, conflict, 1))
                        lnk_seq += int(aux_rng.integers(1, 8))
                        lid = f"LNK_{yr_tag}_{lnk_seq:06d}"
                        tid = ev_tkt_id[int(ev_a)]
                        oid = ev_ord_id[int(ev_b)]
                        link_rows.append({
                            "link_id": lid,
                            "ticket_id": tid,
                            "order_id": oid,
                            "area": area,
                            "event_date": _format_date(cal_date, area),
                            "substation_sector": sec_str,
                            "feeder_class": cls_str,
                            "cause_code": cau_str,
                            "match_rule": "KEY4_EXACT",
                            "export_batch": f"ETL_LNK_{cal_date.year}",
                        })
                        if fpi_flag:
                            fpi_seq += int(aux_rng.integers(1, 9))
                            fpi_rows.append({
                                "fpi_log_id": f"FPI_{yr_tag}_{fpi_seq:06d}",
                                "ticket_id": tid,
                                "area": area,
                                "event_date": _format_date(cal_date, area),
                                "substation_sector": sec_str,
                                "feeder_class": cls_str,
                                "fpi_phase": PHASE_NAMES[ph_a],
                                "fault_current_a": round(float(np.clip(aux_rng.lognormal(np.log(615.0), 0.34), 140.0, 2450.0)), 1),
                                "record_status": "VALID",
                                "export_batch": f"SCADA_FPI_{cal_date.year}",
                            })

    # Bit-for-bit verification against core.simulate_step1
    s1_ref = core.simulate_step1(np.random.default_rng(seed * 10 + 1))
    assert len(cell_check) == len(s1_ref["cells"]), "S1 cell count mismatch vs core.py"
    assert len(pair_check) == len(s1_ref["pairs"]), "S1 pair count mismatch vs core.py"
    for i, field in enumerate(("area", "year", "day", "cls", "cell_size", "day_tot", "m_linked", "has_fpi", "conflict", "is_false")):
        arr = np.array([r[i] for r in pair_check], dtype=np.int32)
        assert np.array_equal(arr, s1_ref["pairs"][field]), f"S1 pair mismatch on {field}"

    df_call = pd.DataFrame(call_rows)
    df_crew = pd.DataFrame(crew_rows)
    df_link = pd.DataFrame(link_rows)
    df_fpi = pd.DataFrame(fpi_rows)

    # Shuffle clean records realistically by date and auxiliary permutation so true/false links are interleaved
    df_call = df_call.iloc[aux_rng.permutation(len(df_call))].reset_index(drop=True)
    df_crew = df_crew.iloc[aux_rng.permutation(len(df_crew))].reset_index(drop=True)
    df_link = df_link.iloc[aux_rng.permutation(len(df_link))].reset_index(drop=True)
    df_fpi = df_fpi.iloc[aux_rng.permutation(len(df_fpi))].reset_index(drop=True)

    return df_call, df_crew, df_link, df_fpi, s1_ref


def _simulate_step2_records(seed=SEED):
    """Build feeder register, 129,600-row 1.5h RTU heartbeat log, and 4,325-row FLISR fault log from core.simulate_step2."""
    s2 = core.simulate_step2(np.random.default_rng(seed * 10 + 2))
    aux_rng = np.random.default_rng(seed * 100 + 22)

    # Round customers_2028 to integers summing strictly to core.N_CUST_2028 per area
    cust_int = np.zeros(core.N_FEEDERS, dtype=int)
    for a in range(core.N_AREAS):
        m = s2["feeder_area"] == a
        raw = s2["cust_2028"][m]
        fl = np.floor(raw).astype(int)
        rem = int(round(core.N_CUST_2028[a])) - int(fl.sum())
        order = np.argsort(-(raw - fl))
        fl[order[:rem]] += 1
        cust_int[m] = fl

    # Build irregular-step feeder IDs per area
    feeder_ids = []
    for a_idx, area in enumerate(AREAS):
        apfx = AREA_PREFIX[area]
        steps = aux_rng.integers(2, 11, size=core.N_FEEDERS_PER_AREA)
        nums = 100 + np.cumsum(steps)
        feeder_ids.extend([f"FDR_{apfx}_{int(v):03d}" for v in nums])

    reg_rows = []
    for f in range(core.N_FEEDERS):
        a_idx = int(s2["feeder_area"][f])
        area = AREAS[a_idx]
        apfx = AREA_PREFIX[area]
        tier_idx = int(s2["feeder_tier"][f])
        tier_name = FEEDER_TIERS[tier_idx]
        # Physical attributes independent of hidden sticky regime
        len_base = {0: 11.5, 1: 18.0, 2: 27.5}[tier_idx]
        length_km = round(float(np.clip(len_base * np.exp(aux_rng.normal(0.0, 0.22)), 4.2, 54.0)), 2)
        rated_kva = int(aux_rng.choice([4000, 6300, 8000, 10000, 12500]))
        switches = int(aux_rng.integers(3, 10))
        vendor = MODEM_VENDORS[int(aux_rng.integers(0, len(MODEM_VENDORS)))]
        sub_code = f"SUB_{apfx}_{int(aux_rng.integers(1, 7)):02d}"
        reg_rows.append({
            "feeder_id": feeder_ids[f],
            "area": area,
            "substation_code": sub_code,
            "feeder_tier": tier_name,
            "length_km": length_km,
            "rated_kva": rated_kva,
            "switch_count": switches,
            "modem_vendor": vendor,
            "customers_2028": int(cust_int[f]),
            "expected_faults_2028": round(float(s2["faults_2028"][f]), 3),
            "manual_excess_min": round(float(s2["excess_min"][f]), 2),
            "hist_poll_hr": core.DELTA_HIST_HR,
            "hist_cache_ttl_hr": core.V_HIST_HR,
            "plan_2028_poll_hr": core.DELTA_2028_HR,
            "plan_2028_cache_ttl_hr": float(s2["v_2028"][f]),
        })
    df_reg = pd.DataFrame(reg_rows)

    # 129,600 sequential 1.5-hour RTU heartbeats: 2025-11-28 06:00:00 -> 2026-02-03 16:30:00 UTC
    # Exactly 540 polls in calendar year 2025 and 540 polls in calendar year 2026, zero boundary gap.
    ts_list = [
        (RTU_START_UTC + dt.timedelta(minutes=90 * t)).strftime("%Y-%m-%d %H:%M:%S")
        for t in range(core.N_POLLS_HIST)
    ]
    n_polls_tot = core.N_FEEDERS * core.N_POLLS_HIST
    poll_ids = _irregular_ids("POL", n_polls_tot, aux_rng, start=1040, step_lo=1, step_hi=7, width=7)

    feeder_col = np.repeat(feeder_ids, core.N_POLLS_HIST)
    area_col = np.repeat([AREAS[a] for a in s2["feeder_area"]], core.N_POLLS_HIST)
    ts_col = np.tile(ts_list, core.N_FEEDERS)
    flat_state = s2["polls"].reshape(-1)
    status_col = np.where(flat_state == 1, "FAIL", "OK")

    sig_vals = np.round(np.clip(aux_rng.normal(-71.5, 4.8, size=n_polls_tot), -91.0, -54.0), 1)
    lat_vals = np.round(np.clip(aux_rng.lognormal(np.log(88.0), 0.28, size=n_polls_tot), 28.0, 320.0), 1)
    sig_str = np.where(flat_state == 0, [f"{v:.1f}" for v in sig_vals], "")
    lat_str = np.where(flat_state == 0, [f"{v:.1f}" for v in lat_vals], "")
    batch_col = np.where(np.tile(np.arange(core.N_POLLS_HIST), core.N_FEEDERS) < 540, "SCADA_HB_2025", "SCADA_HB_2026")

    df_rtu = pd.DataFrame({
        "poll_id": poll_ids,
        "feeder_id": feeder_col,
        "area": area_col,
        "poll_ts_utc": ts_col,
        "rtu_status": status_col,
        "signal_dbm": sig_str,
        "roundtrip_ms": lat_str,
        "export_batch": batch_col,
    })

    # 4,325 historical 2025-2026 FLISR fault records under 1.5h / 6.0h TTL
    flt_rows = []
    flt_seq = 305
    for f in range(core.N_FEEDERS):
        area = AREAS[int(s2["feeder_area"][f])]
        fid = feeder_ids[f]
        exc_f = float(s2["excess_min"][f])
        for yr, nf, nl in (
            (2025, int(s2["hist_faults_2025"][f]), int(s2["hist_lockouts_2025"][f])),
            (2026, int(s2["hist_faults_2026"][f]), int(s2["hist_lockouts_2026"][f])),
        ):
            outcomes = ["STALE_LOCKOUT"] * nl + ["AUTO_RESTORED"] * (nf - nl)
            aux_rng.shuffle(outcomes)
            day_offsets = sorted(aux_rng.integers(0, 365, size=nf).tolist())
            for k in range(nf):
                flt_seq += int(aux_rng.integers(1, 9))
                fdate = dt.date(yr, 1, 1) + dt.timedelta(days=int(day_offsets[k]))
                outc = outcomes[k]
                if outc == "STALE_LOCKOUT":
                    rest_m = round(float(np.clip(exc_f * np.exp(aux_rng.normal(0.0, 0.14)), 42.0, 145.0)), 2)
                else:
                    rest_m = round(float(np.clip(aux_rng.lognormal(np.log(4.4), 0.36), 1.4, 14.5)), 2)
                flt_rows.append({
                    "fault_id": f"FLS_{str(yr)[2:]}_{flt_seq:06d}",
                    "feeder_id": fid,
                    "area": area,
                    "fault_date": _format_date(fdate, area),
                    "hist_poll_hr": core.DELTA_HIST_HR,
                    "hist_cache_ttl_hr": core.V_HIST_HR,
                    "flisr_outcome": outc,
                    "restoration_min": rest_m,
                    "record_status": "VALID",
                    "export_batch": f"FLISR_ARC_{yr}",
                })
    df_flisr = pd.DataFrame(flt_rows)
    df_flisr = df_flisr.iloc[aux_rng.permutation(len(df_flisr))].reset_index(drop=True)

    return df_reg, df_rtu, df_flisr, s2


def _simulate_step3_records(seed=SEED):
    """Build 21,000 underground OMS outages, 10,563 desk reconciliations, and 1,681 blind 2G AMI reads from core.simulate_step3."""
    s3 = core.simulate_step3(np.random.default_rng(seed * 10 + 3))
    aux_rng = np.random.default_rng(seed * 100 + 33)

    n_tot = len(s3["area"])
    outage_ids = _irregular_ids("CBL", n_tot, aux_rng, start=1050, step_lo=1, step_hi=8, width=6)

    oms_rows = []
    desk_rows = []
    ami_rows = []
    aud_seq = 500
    ami_seq = 310

    as_of_date = dt.date(2027, 3, 1)

    for i in range(n_tot):
        a_idx = int(s3["area"][i])
        area = AREAS[a_idx]
        apfx = AREA_PREFIX[area]
        yr = 2023 + int(s3["year"][i])
        days_in_yr = 366 if yr == 2024 else 365
        odate = dt.date(yr, 1, 1) + dt.timedelta(days=int(aux_rng.integers(0, days_in_yr)))

        pil = bool(s3["is_pilot"][i])
        gen_str = "PILOT_2G_AMI" if pil else "LEGACY_NON_AMI"
        # 4 pilot substations (01..04) and 21 legacy substations (05..25) per province
        sub_idx = int(aux_rng.integers(1, 5)) if pil else int(aux_rng.integers(5, 26))
        sub_code = f"CS_{apfx}_{sub_idx:02d}"

        c_aff = int(max(round(float(s3["cust"][i])), 1))
        oms_m = round(float(s3["oms_min"][i]), 2)
        oid = outage_ids[i]

        oms_rows.append({
            "outage_id": oid,
            "area": area,
            "outage_date": _format_date(odate, area),
            "substation_code": sub_code,
            "substation_gen": gen_str,
            "cable_class": CABLE_CLASSES[int(s3["cable_cls"][i])],
            "customers_affected": c_aff,
            "oms_provisional_min": oms_m,
            "record_status": "VALID",
            "export_batch": f"OMS_UG_{yr}",
        })

        if bool(s3["is_audited"][i]):
            aud_seq += int(aux_rng.integers(1, 8))
            adate = min(odate + dt.timedelta(days=int(aux_rng.integers(2, 24))), as_of_date)
            desk_rows.append({
                "audit_id": f"AUD_{str(yr)[2:]}_{aud_seq:06d}",
                "outage_id": oid,
                "area": area,
                "audit_date": _format_date(adate, area),
                "desk_reconciled_min": round(float(s3["desk_min"][i]), 2),
                "review_channel": "OMS_WORKSTATION",
                "record_status": "VALID",
                "export_batch": f"DESK_REC_{yr}",
            })

            if not np.isnan(s3["ami_min"][i]):
                ami_seq += int(aux_rng.integers(1, 9))
                vdate = min(odate + dt.timedelta(days=int(aux_rng.integers(5, 36))), as_of_date)
                m_cnt = int(max(3, round(c_aff * float(aux_rng.uniform(0.64, 0.91)))))
                ami_rows.append({
                    "ami_ver_id": f"AMI_{str(yr)[2:]}_{ami_seq:06d}",
                    "outage_id": oid,
                    "area": area,
                    "verify_date": _format_date(vdate, area),
                    "ami_verified_min": round(float(s3["ami_min"][i]), 2),
                    "meter_sample_count": m_cnt,
                    "verification_source": "AMI_2G_HEADEND",
                    "record_status": "VALID",
                    "export_batch": f"AMI_2G_{yr}",
                })

    df_oms = pd.DataFrame(oms_rows)
    df_desk = pd.DataFrame(desk_rows)
    df_ami = pd.DataFrame(ami_rows)

    df_oms = df_oms.iloc[aux_rng.permutation(len(df_oms))].reset_index(drop=True)
    df_desk = df_desk.iloc[aux_rng.permutation(len(df_desk))].reset_index(drop=True)
    df_ami = df_ami.iloc[aux_rng.permutation(len(df_ami))].reset_index(drop=True)

    return df_oms, df_desk, df_ami, s3


def _build_operating_plan():
    rows = [
        ("Bergamo", 2028, 480000, 1.14, 1.12, 36.0, 48.0, 2840.5, 18),
        ("Brescia", 2028, 540000, 1.06, 1.15, 36.0, 48.0, 3215.2, 21),
        ("Modena",  2028, 340000, 1.08, 0.96, 36.0, 48.0, 1984.8, 13),
        ("Novara",  2028, 260000, 0.94, 0.95, 36.0, 48.0, 1542.6, 10),
        ("Verona",  2028, 420000, 1.12, 1.08, 36.0, 48.0, 2490.3, 16),
    ]
    return pd.DataFrame(rows, columns=[
        "area", "plan_year", "served_customers_2028",
        "overhead_exposure_scale_2028", "cable_exposure_scale_2028",
        "tiqe_defer_ceiling_min", "tiqe_activate_floor_min",
        "mv_line_length_km_2028", "primary_substations_2028",
    ])


def _build_distractors(seed=SEED):
    rng = np.random.default_rng(seed * 100 + 99)

    # Distractor 1: SF6 gas pressure & refill inventory (384 rows, 2026)
    sf6_rows = []
    sf6_seq = 220
    bay_types = ["GIS_BUS_20KV", "RMU_TANK_20KV", "CIRCUIT_BREAKER_MV"]
    statuses = ["NOMINAL", "NOMINAL", "NOMINAL", "NOMINAL", "TOPUP_COMPLETED", "SEAL_WATCH"]
    counts_sf6 = {"Bergamo": 83, "Brescia": 94, "Modena": 67, "Novara": 58, "Verona": 82}
    for area, cnt in counts_sf6.items():
        apfx = AREA_PREFIX[area]
        for _ in range(cnt):
            sf6_seq += int(rng.integers(1, 9))
            idate = dt.date(2026, 1, 5) + dt.timedelta(days=int(rng.integers(0, 352)))
            st = statuses[int(rng.integers(0, len(statuses)))]
            press = round(float(np.clip(rng.normal(1.42 if st == "NOMINAL" else 1.29, 0.06), 1.12, 1.62)), 2)
            topup = round(float(rng.uniform(0.4, 2.8)), 2) if st == "TOPUP_COMPLETED" else 0.0
            sf6_rows.append({
                "cylinder_log_id": f"SF6_26_{sf6_seq:05d}",
                "area": area,
                "substation_code": f"SUB_{apfx}_{int(rng.integers(1, 13)):02d}",
                "inspection_date": idate.strftime("%Y-%m-%d"),
                "bay_type": bay_types[int(rng.integers(0, len(bay_types)))],
                "sf6_pressure_bar": press,
                "topup_kg": topup,
                "leak_check_status": st,
                "maintenance_unit": f"MTN_{apfx}_HV",
            })
    df_sf6 = pd.DataFrame(sf6_rows).iloc[rng.permutation(len(sf6_rows))].reset_index(drop=True)

    # Distractor 2: Aerial bucket-truck hydraulic & dielectric safety inspections (462 rows, 2026)
    fleet_rows = []
    flt_seq = 410
    letters = list("ABCDEFGHJKLMNPRSTUVWXZ")
    counts_fleet = {"Bergamo": 101, "Brescia": 114, "Modena": 79, "Novara": 66, "Verona": 102}
    for area, cnt in counts_fleet.items():
        apfx = AREA_PREFIX[area]
        depots = DEPOTS_BY_AREA[area]
        plates = [
            f"{letters[int(rng.integers(0, len(letters)))]}{letters[int(rng.integers(0, len(letters)))]}"
            f"{int(rng.integers(100, 999))}"
            f"{letters[int(rng.integers(0, len(letters)))]}{letters[int(rng.integers(0, len(letters)))]}"
            for _ in range(18)
        ]
        for _ in range(cnt):
            flt_seq += int(rng.integers(1, 9))
            idate = dt.date(2026, 1, 4) + dt.timedelta(days=int(rng.integers(0, 358)))
            outcome = "PASS" if rng.random() < 0.93 else "RETEST_REQUIRED"
            fleet_rows.append({
                "inspection_id": f"FLT_26_{flt_seq:05d}",
                "area": area,
                "depot_code": depots[int(rng.integers(0, len(depots)))],
                "vehicle_plate": plates[int(rng.integers(0, len(plates)))],
                "inspection_date": idate.strftime("%Y-%m-%d"),
                "boom_reach_m": float(rng.choice([16.5, 18.0, 21.0, 24.5])),
                "dielectric_kv_test": round(float(rng.normal(46.0, 1.1)), 1),
                "hydraulic_bar": round(float(rng.normal(182.0, 7.5)), 1),
                "cert_outcome": outcome,
            })
    df_fleet = pd.DataFrame(fleet_rows).iloc[rng.permutation(len(fleet_rows))].reset_index(drop=True)
    return df_sf6, df_fleet


def _inject_layer1_mess(tables, seed=SEED):
    """Apply deterministic, strictly neutral Layer 1 operational mess (exact duplicates, CANCELLED/TEST rows, area drift)."""
    rng = np.random.default_rng(seed * 100 + 77)
    out = {}

    # 1. call_center_tickets: area whitespace/case drift, ~0.8% CANCELLED/TEST rows, ~1.4% exact duplicates
    df_call = tables["call_tickets"].copy()
    df_call["area"] = [_drift_area(a, rng, 0.032) for a in df_call["area"]]
    n_bad_call = 207
    bad_call_rows = []
    bseq = 910000
    for _ in range(n_bad_call):
        bseq += int(rng.integers(1, 13))
        area = AREAS[int(rng.integers(0, len(AREAS)))]
        apfx = AREA_PREFIX[area]
        d = BASE_DATE_2023 + dt.timedelta(days=int(rng.integers(0, core.N_DAYS_S1)))
        bad_call_rows.append({
            "ticket_id": f"TKT_{str(d.year)[2:]}_{bseq:06d}",
            "area": area,
            "event_date": _format_date(d, area),
            "substation_sector": f"SEC_{apfx}_{int(rng.integers(1, 7)):02d}",
            "feeder_class": core.FEEDER_CLASSES[int(rng.integers(0, 4))],
            "cause_code": CAUSE_CODES[int(rng.integers(0, 6))],
            "ticket_cmi": round(float(rng.lognormal(np.log(820.0), 0.55)), 2),
            "caller_count": int(rng.integers(1, 9)),
            "record_status": "CANCELLED" if rng.random() < 0.62 else "TEST",
            "export_batch": f"CC_EXP_{d.year}Q{(d.month - 1) // 3 + 1}",
        })
    df_call = pd.concat([df_call, pd.DataFrame(bad_call_rows)], ignore_index=True)
    df_call = _inject_exact_duplicates(df_call, rng, 0.014)
    df_call = df_call.iloc[rng.permutation(len(df_call))].reset_index(drop=True)
    out["call_tickets"] = df_call

    # 2. crew_dispatch_tickets: area drift, ~0.8% CANCELLED/TEST rows, ~1.4% exact duplicates
    df_crew = tables["crew_orders"].copy()
    df_crew["area"] = [_drift_area(a, rng, 0.030) for a in df_crew["area"]]
    n_bad_crew = 214
    bad_crew_rows = []
    oseq = 920000
    for _ in range(n_bad_crew):
        oseq += int(rng.integers(1, 13))
        area = AREAS[int(rng.integers(0, len(AREAS)))]
        apfx = AREA_PREFIX[area]
        d = BASE_DATE_2023 + dt.timedelta(days=int(rng.integers(0, core.N_DAYS_S1)))
        bad_crew_rows.append({
            "order_id": f"ORD_{str(d.year)[2:]}_{oseq:06d}",
            "area": area,
            "event_date": _format_date(d, area),
            "substation_sector": f"SEC_{apfx}_{int(rng.integers(1, 7)):02d}",
            "feeder_class": core.FEEDER_CLASSES[int(rng.integers(0, 4))],
            "cause_code": CAUSE_CODES[int(rng.integers(0, 6))],
            "crew_cmi": round(float(rng.lognormal(np.log(910.0), 0.52)), 2),
            "repaired_phase": PHASE_NAMES[int(rng.integers(0, 3))],
            "dispatch_depot": DEPOTS_BY_AREA[area][int(rng.integers(0, 2))],
            "record_status": "CANCELLED" if rng.random() < 0.58 else "TEST",
            "export_batch": f"WO_EXP_{d.year}Q{(d.month - 1) // 3 + 1}",
        })
    df_crew = pd.concat([df_crew, pd.DataFrame(bad_crew_rows)], ignore_index=True)
    df_crew = _inject_exact_duplicates(df_crew, rng, 0.014)
    df_crew = df_crew.iloc[rng.permutation(len(df_crew))].reset_index(drop=True)
    out["crew_orders"] = df_crew

    # 3. legacy_overhead_linkage: area drift, ~1.2% exact duplicates
    df_link = tables["linkage"].copy()
    df_link["area"] = [_drift_area(a, rng, 0.028) for a in df_link["area"]]
    df_link = _inject_exact_duplicates(df_link, rng, 0.012)
    df_link = df_link.iloc[rng.permutation(len(df_link))].reset_index(drop=True)
    out["linkage"] = df_link

    # 4. substation_fpi_phase_log: area drift, ~0.7% TEST rows, ~1.2% exact duplicates
    df_fpi = tables["fpi_log"].copy()
    df_fpi["area"] = [_drift_area(a, rng, 0.025) for a in df_fpi["area"]]
    n_bad_fpi = 47
    bad_fpi_rows = []
    fseq = 880000
    for _ in range(n_bad_fpi):
        fseq += int(rng.integers(1, 13))
        area = AREAS[int(rng.integers(0, len(AREAS)))]
        apfx = AREA_PREFIX[area]
        d = BASE_DATE_2023 + dt.timedelta(days=int(rng.integers(0, core.N_DAYS_S1)))
        bad_fpi_rows.append({
            "fpi_log_id": f"FPI_{str(d.year)[2:]}_{fseq:06d}",
            "ticket_id": f"TKT_{str(d.year)[2:]}_{950000 + fseq % 40000:06d}",
            "area": area,
            "event_date": _format_date(d, area),
            "substation_sector": f"SEC_{apfx}_{int(rng.integers(1, 7)):02d}",
            "feeder_class": core.FEEDER_CLASSES[int(rng.integers(0, 4))],
            "fpi_phase": PHASE_NAMES[int(rng.integers(0, 3))],
            "fault_current_a": round(float(rng.uniform(180.0, 950.0)), 1),
            "record_status": "TEST",
            "export_batch": f"SCADA_FPI_{d.year}",
        })
    df_fpi = pd.concat([df_fpi, pd.DataFrame(bad_fpi_rows)], ignore_index=True)
    df_fpi = _inject_exact_duplicates(df_fpi, rng, 0.012)
    df_fpi = df_fpi.iloc[rng.permutation(len(df_fpi))].reset_index(drop=True)
    out["fpi_log"] = df_fpi

    # 5. rtu_heartbeat_log: ~0.5% diagnostic TEST polls (off-cadence) + ~1.0% exact duplicates
    df_rtu = tables["rtu_log"].copy()
    n_bad_rtu = 643
    reg_df = tables["feeder_reg"]
    bad_rtu_rows = []
    rseq = 9100000
    for _ in range(n_bad_rtu):
        rseq += int(rng.integers(1, 15))
        ridx = int(rng.integers(0, len(reg_df)))
        fid = reg_df.at[ridx, "feeder_id"]
        area = reg_df.at[ridx, "area"]
        # Off-cadence diagnostic poll timestamp strictly inside 2025-11-28..2026-02-03
        t_off = int(rng.integers(0, core.N_POLLS_HIST - 1))
        extra_m = int(rng.choice([13, 27, 41, 52]))
        ts = RTU_START_UTC + dt.timedelta(minutes=90 * t_off + extra_m)
        bad_rtu_rows.append({
            "poll_id": f"POL_{rseq:07d}",
            "feeder_id": fid,
            "area": area,
            "poll_ts_utc": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "rtu_status": "TEST",
            "signal_dbm": f"{float(rng.normal(-70.0, 4.0)):.1f}",
            "roundtrip_ms": f"{float(rng.normal(85.0, 15.0)):.1f}",
            "export_batch": f"SCADA_DIAG_{ts.year}",
        })
    df_rtu = pd.concat([df_rtu, pd.DataFrame(bad_rtu_rows)], ignore_index=True)
    df_rtu = _inject_exact_duplicates(df_rtu, rng, 0.010)
    # Sort mostly by poll_ts_utc + feeder_id so file reads like a genuine chronological SCADA historian export
    df_rtu = df_rtu.sort_values(["poll_ts_utc", "feeder_id", "poll_id"], kind="mergesort").reset_index(drop=True)
    out["rtu_log"] = df_rtu

    # 6. flisr_fault_history: area drift, ~0.7% CANCELLED/TEST rows, ~1.2% exact duplicates
    df_flisr = tables["flisr_hist"].copy()
    df_flisr["area"] = [_drift_area(a, rng, 0.025) for a in df_flisr["area"]]
    n_bad_flisr = 31
    bad_flisr_rows = []
    flseq = 870000
    for _ in range(n_bad_flisr):
        flseq += int(rng.integers(1, 13))
        ridx = int(rng.integers(0, len(reg_df)))
        area = reg_df.at[ridx, "area"]
        yr = int(rng.choice([2025, 2026]))
        fdate = dt.date(yr, 1, 1) + dt.timedelta(days=int(rng.integers(0, 365)))
        bad_flisr_rows.append({
            "fault_id": f"FLS_{str(yr)[2:]}_{flseq:06d}",
            "feeder_id": reg_df.at[ridx, "feeder_id"],
            "area": area,
            "fault_date": _format_date(fdate, area),
            "hist_poll_hr": core.DELTA_HIST_HR,
            "hist_cache_ttl_hr": core.V_HIST_HR,
            "flisr_outcome": "AUTO_RESTORED",
            "restoration_min": round(float(rng.uniform(2.5, 9.0)), 2),
            "record_status": "CANCELLED" if rng.random() < 0.6 else "TEST",
            "export_batch": f"FLISR_ARC_{yr}",
        })
    df_flisr = pd.concat([df_flisr, pd.DataFrame(bad_flisr_rows)], ignore_index=True)
    df_flisr = _inject_exact_duplicates(df_flisr, rng, 0.012)
    df_flisr = df_flisr.iloc[rng.permutation(len(df_flisr))].reset_index(drop=True)
    out["flisr_hist"] = df_flisr

    # 7. underground_oms_provisional: area drift, ~0.8% CANCELLED/TEST rows, ~1.3% exact duplicates
    df_oms = tables["ug_oms"].copy()
    df_oms["area"] = [_drift_area(a, rng, 0.030) for a in df_oms["area"]]
    n_bad_oms = 169
    bad_oms_rows = []
    cseq = 940000
    for _ in range(n_bad_oms):
        cseq += int(rng.integers(1, 13))
        area = AREAS[int(rng.integers(0, len(AREAS)))]
        apfx = AREA_PREFIX[area]
        yr = int(rng.integers(2023, 2027))
        d = dt.date(yr, 1, 1) + dt.timedelta(days=int(rng.integers(0, 365)))
        bad_oms_rows.append({
            "outage_id": f"CBL_{cseq:06d}",
            "area": area,
            "outage_date": _format_date(d, area),
            "substation_code": f"CS_{apfx}_{int(rng.integers(5, 26)):02d}",
            "substation_gen": "LEGACY_NON_AMI",
            "cable_class": CABLE_CLASSES[int(rng.integers(0, 3))],
            "customers_affected": int(rng.integers(45, 290)),
            "oms_provisional_min": round(float(rng.lognormal(np.log(58.0), 0.40)), 2),
            "record_status": "CANCELLED" if rng.random() < 0.60 else "TEST",
            "export_batch": f"OMS_UG_{yr}",
        })
    df_oms = pd.concat([df_oms, pd.DataFrame(bad_oms_rows)], ignore_index=True)
    df_oms = _inject_exact_duplicates(df_oms, rng, 0.013)
    df_oms = df_oms.iloc[rng.permutation(len(df_oms))].reset_index(drop=True)
    out["ug_oms"] = df_oms

    # 8. desk_audit_reconciliations: area drift, ~0.6% CANCELLED/TEST rows, ~1.2% exact duplicates
    df_desk = tables["desk_audit"].copy()
    df_desk["area"] = [_drift_area(a, rng, 0.028) for a in df_desk["area"]]
    n_bad_desk = 64
    bad_desk_rows = []
    aseq = 960000
    for _ in range(n_bad_desk):
        aseq += int(rng.integers(1, 13))
        area = AREAS[int(rng.integers(0, len(AREAS)))]
        yr = int(rng.integers(2023, 2027))
        d = dt.date(yr, 1, 1) + dt.timedelta(days=int(rng.integers(0, 365)))
        bad_desk_rows.append({
            "audit_id": f"AUD_{str(yr)[2:]}_{aseq:06d}",
            "outage_id": f"CBL_{940000 + aseq % 5000:06d}",
            "area": area,
            "audit_date": _format_date(d, area),
            "desk_reconciled_min": round(float(rng.lognormal(np.log(64.0), 0.38)), 2),
            "review_channel": "OMS_WORKSTATION",
            "record_status": "CANCELLED" if rng.random() < 0.55 else "TEST",
            "export_batch": f"DESK_REC_{yr}",
        })
    df_desk = pd.concat([df_desk, pd.DataFrame(bad_desk_rows)], ignore_index=True)
    df_desk = _inject_exact_duplicates(df_desk, rng, 0.012)
    df_desk = df_desk.iloc[rng.permutation(len(df_desk))].reset_index(drop=True)
    out["desk_audit"] = df_desk

    # 9. ami_blind_verification: area drift, ~0.6% TEST rows, ~1.1% exact duplicates
    df_ami = tables["ami_blind"].copy()
    df_ami["area"] = [_drift_area(a, rng, 0.024) for a in df_ami["area"]]
    n_bad_ami = 11
    bad_ami_rows = []
    vseq = 980000
    for _ in range(n_bad_ami):
        vseq += int(rng.integers(1, 13))
        area = AREAS[int(rng.integers(0, len(AREAS)))]
        yr = int(rng.integers(2023, 2027))
        d = dt.date(yr, 1, 1) + dt.timedelta(days=int(rng.integers(0, 365)))
        bad_ami_rows.append({
            "ami_ver_id": f"AMI_{str(yr)[2:]}_{vseq:06d}",
            "outage_id": f"CBL_{945000 + vseq % 5000:06d}",
            "area": area,
            "verify_date": _format_date(d, area),
            "ami_verified_min": round(float(rng.lognormal(np.log(62.0), 0.35)), 2),
            "meter_sample_count": int(rng.integers(15, 110)),
            "verification_source": "AMI_2G_HEADEND",
            "record_status": "TEST",
            "export_batch": f"AMI_2G_{yr}",
        })
    df_ami = pd.concat([df_ami, pd.DataFrame(bad_ami_rows)], ignore_index=True)
    df_ami = _inject_exact_duplicates(df_ami, rng, 0.011)
    df_ami = df_ami.iloc[rng.permutation(len(df_ami))].reset_index(drop=True)
    out["ami_blind"] = df_ami

    # Unmodified reference & distractor tables
    out["plan"] = tables["plan"].copy()
    out["feeder_reg"] = tables["feeder_reg"].copy()
    out["dist_sf6"] = tables["dist_sf6"].copy()
    out["dist_fleet"] = tables["dist_fleet"].copy()

    return out


def generate_world(seed=SEED):
    """Build clean tables, messy shipped tables, and core.py references deterministically."""
    df_call, df_crew, df_link, df_fpi, s1_ref = _simulate_step1_records(seed)
    df_reg, df_rtu, df_flisr, s2_ref = _simulate_step2_records(seed)
    df_oms, df_desk, df_ami, s3_ref = _simulate_step3_records(seed)
    df_plan = _build_operating_plan()
    df_sf6, df_fleet = _build_distractors(seed)

    clean = {
        "plan": df_plan,
        "call_tickets": df_call,
        "crew_orders": df_crew,
        "linkage": df_link,
        "fpi_log": df_fpi,
        "feeder_reg": df_reg,
        "rtu_log": df_rtu,
        "flisr_hist": df_flisr,
        "ug_oms": df_oms,
        "desk_audit": df_desk,
        "ami_blind": df_ami,
        "dist_sf6": df_sf6,
        "dist_fleet": df_fleet,
    }
    shipped = _inject_layer1_mess(clean, seed)
    return {
        "seed": seed,
        "clean": clean,
        "shipped": shipped,
        "core_refs": {"s1": s1_ref, "s2": s2_ref, "s3": s3_ref},
    }


if __name__ == "__main__":
    w = generate_world()
    for k, df in w["clean"].items():
        s = w["shipped"][k]
        print(f"{FILES[k]:44s}  clean={len(df):7d}  shipped={len(s):7d}")
