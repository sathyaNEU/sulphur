#!/usr/bin/env python3
"""WBMPA H2 2027 IURC Cause No. 46182 & FERC Order 888 Energy Balance Conformance ETL.

Reads raw operational extracts from WBMPA's 2028-04-21 regulatory cut (target/) and produces the
unified H2 2027 agency filing conformance ledger (wbmpa_h2_2027_filing_conformance.csv).

Usage:
    python3 wbmpa_h2_2027_conformance_etl.py --input target --output wbmpa_h2_2027_filing_conformance.csv
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import xml.etree.ElementTree as ET
from collections import defaultdict

import numpy as np
from openpyxl import load_workbook

EST_TZ = dt.timezone(dt.timedelta(hours=-5))
BASE_DATE = dt.date(2026, 7, 1)
N_DAYS = 580
H2_D0, H2_D1 = 365, 549       # 2027-07-01 through 2027-12-31 inclusive (184 days)
N_H2_HOURS = (H2_D1 - H2_D0) * 24  # 4,416 hours
H2_MONTHS = ("2027-07", "2027-08", "2027-09", "2027-10", "2027-11", "2027-12")
H2_MONTH_DAYS = (31, 31, 30, 31, 30, 31)

CLASSES = ("Res_ElecHeat", "Res_GasHeat", "Comm_General", "Ind_ThreeShift", "Muni_Ag_Water")
CLASS_RETAIL_RATE = {
    "Res_ElecHeat": 124.50,
    "Res_GasHeat": 128.00,
    "Comm_General": 114.20,
    "Ind_ThreeShift": 82.60,
    "Muni_Ag_Water": 96.40,
}
EMBEDDED_BASE_PCA_RATE = 53.65
CERTIFIED_12KV_LOSS_PCT = 3.42
V_BASE_KV = 69.0
S_BASE_MVA = 100.0
Z_BASE_OHM = (V_BASE_KV ** 2) / S_BASE_MVA


def _est_hour_index(iso_ts):
    """Map an ISO-8601 timestamp with explicit offset to 0-based H2 2027 EST hour index (0..4415) or None."""
    d_est = dt.datetime.fromisoformat(iso_ts).astimezone(EST_TZ)
    h2_start = dt.datetime(2027, 7, 1, 0, 0, 0, tzinfo=EST_TZ)
    diff = int((d_est - h2_start).total_seconds() // 3600)
    return diff if 0 <= diff < N_H2_HOURS else None


def _day_index(iso_date):
    return (dt.date.fromisoformat(iso_date) - BASE_DATE).days


def load_miso_s105(tdir):
    """Conform MISO wholesale settlements to final S105 vintage on fixed H2 2027 EST (4,416 hours)."""
    by_hr = {}
    with open(os.path.join(tdir, "miso_wholesale_settlements_2027.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["statement_vintage"].strip() != "S105":
                continue
            hi = _est_hour_index(row["operating_ts_local"])
            if hi is None:
                continue
            by_hr[hi] = {
                "bulk_injection_mwh": float(row["bulk_injection_mwh"]),
                "net_native_supply_mwh": float(row["net_native_supply_mwh"]),
                "wholesale_energy_cost_usd": float(row["wholesale_energy_cost_usd"]),
                "lmp_usd_mwh": float(row["lmp_usd_mwh"]),
                "metered_coop_wheeling_mwh": float(row["metered_coop_wheeling_mwh"]),
            }
    assert len(by_hr) == N_H2_HOURS, "Expected 4,416 S105 hours, got %d" % len(by_hr)
    net_supply = sum(v["net_native_supply_mwh"] for v in by_hr.values())
    wholesale_cost = sum(v["wholesale_energy_cost_usd"] for v in by_hr.values())
    coop_wheel = sum(v["metered_coop_wheeling_mwh"] for v in by_hr.values())
    cert_12kv = net_supply * (CERTIFIED_12KV_LOSS_PCT / 100.0)
    return {
        "net_native_supply_mwh": net_supply,
        "net_wholesale_cost_usd": wholesale_cost,
        "coop_wheeling_mwh": coop_wheel,
        "cert_12kv_loss_mwh": cert_12kv,
        "hourly": by_hr,
    }


def run_retail_calendarization(tdir):
    """Calendarize WBMPA's 67 staggered CIS retail routes using rate-class AMI daily load profiles."""
    # 1. Build meter-normalized rate-class daily load profiles from 268 sampled AMI meters
    meter_obs = {c: defaultdict(dict) for c in CLASSES}
    with open(os.path.join(tdir, "ami_class_interval_reads_2026_2028.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            d_i = _day_index(rec["service_date"])
            if 0 <= d_i < N_DAYS:
                meter_obs[rec["rate_class"]][rec["meter_id"]][d_i] = float(rec["daily_kwh"])

    profiles = {}
    ami_meter_counts = {}
    for c in CLASSES:
        meters = sorted(meter_obs[c].keys())
        ami_meter_counts[c] = len(meters)
        day_sum = np.zeros(N_DAYS, dtype=float)
        day_cnt = np.zeros(N_DAYS, dtype=float)
        for mid in meters:
            obs = meter_obs[c][mid]
            m_mean = sum(obs.values()) / max(1, len(obs))
            for d_i, val in obs.items():
                day_sum[d_i] += val / max(m_mean, 1e-6)
                day_cnt[d_i] += 1.0
        profiles[c] = np.maximum(0.14, day_sum / np.maximum(1.0, day_cnt))

    # 2. Aggregate CIS premise batches to route-cycle level and calendarize straddling cycles
    route_cycles = defaultdict(float)
    routes_by_class = {c: set() for c in CLASSES}
    with open(os.path.join(tdir, "cis_standard_billing_2026_2028.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            c = row["rate_class"]
            r_id = row["route_id"]
            c0 = _day_index(row["cycle_start_date"])
            c1 = _day_index(row["cycle_end_date"]) + 1  # exclusive end matching service_days
            assert c1 - c0 == int(row["service_days"]), "Date span mismatch on %s" % r_id
            routes_by_class[c].add(r_id)
            route_cycles[(r_id, c, c0, c1)] += float(row["billed_mwh"])

    in_period = {c: 0.0 for c in CLASSES}
    bnd_ami = {c: 0.0 for c in CLASSES}
    bnd_unif = {c: 0.0 for c in CLASSES}
    for (r_id, c, c0, c1), mwh in route_cycles.items():
        if c0 >= H2_D0 and c1 <= H2_D1:
            in_period[c] += mwh
        elif (c0 < H2_D0 < c1) or (c0 < H2_D1 < c1):
            ov0, ov1 = max(c0, H2_D0), min(c1, H2_D1)
            w = profiles[c]
            bnd_ami[c] += mwh * float(np.sum(w[ov0:ov1]) / np.sum(w[c0:c1]))
            bnd_unif[c] += mwh * float(ov1 - ov0) / float(c1 - c0)

    tot_by_class = {c: in_period[c] + bnd_ami[c] for c in CLASSES}
    rev_by_class = {c: tot_by_class[c] * CLASS_RETAIL_RATE[c] for c in CLASSES}
    return {
        "ami_meter_counts": ami_meter_counts,
        "route_counts": {c: len(routes_by_class[c]) for c in CLASSES},
        "in_period_by_class": in_period,
        "bnd_by_class": bnd_ami,
        "bnd_uniform_by_class": bnd_unif,
        "tot_by_class": tot_by_class,
        "rev_by_class": rev_by_class,
        "res_heat_bnd_mwh": bnd_ami["Res_ElecHeat"],
        "ind_shift_bnd_mwh": bnd_ami["Ind_ThreeShift"],
        "total_bnd_mwh": sum(bnd_ami.values()),
        "total_retail_mwh": sum(tot_by_class.values()),
        "total_retail_rev_usd": sum(rev_by_class.values()),
    }


def run_der_tariff_reconciliation(tdir):
    """Apply IURC Cause 46182 DER classification, forfeiture, DR/PF unbundling, EDG inversion, and NEM banks."""
    # 1. Permits master (318 accounts)
    permits = {}
    with open(os.path.join(tdir, "der_interconnection_permits.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="	"):
            permits[row["account_id"]] = {
                "retail_rate": float(row["retail_rate_usd_mwh"]),
                "kw_ac": float(row["nameplate_kw_ac"]),
                "ic_date": row["original_interconnection_date"],
                "pre_2022": row["original_interconnection_date"] < "2022-07-01",
                "purpa_qf": row["purpa_qf_ppa_status"].strip().upper() == "Y",
            }

    # 2. Grandfathering forfeiture events
    forfeit_ym = {}
    forfeit_counts = {"expansion": 0, "storage": 0, "transfer": 0}
    with open(os.path.join(tdir, "der_account_transfers_and_modifications.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="	"):
            aid = row["account_id"]
            if aid not in permits or permits[aid]["purpa_qf"] or not permits[aid]["pre_2022"]:
                continue
            exp_pct = float(row["expansion_pct"] or 0.0)
            exp_batt = row["grid_export_enabled"].strip().upper() == "Y"
            is_trf = row["event_type"].strip() == "ACCOUNT_HOLDER_TRANSFER"
            if exp_pct > 10.0 or exp_batt or is_trf:
                ym = row["event_date"][:7]
                if aid not in forfeit_ym or ym < forfeit_ym[aid]:
                    forfeit_ym[aid] = ym
                    if exp_pct > 10.0:
                        forfeit_counts["expansion"] += 1
                    elif exp_batt:
                        forfeit_counts["storage"] += 1
                    else:
                        forfeit_counts["transfer"] += 1

    # 3. Commercial Demand-Response and Power-Factor non-export riders
    wb_dr = load_workbook(os.path.join(tdir, "commercial_demand_riders_2027.xlsx"), data_only=False)
    ws_enr = wb_dr["Enrolled_Accounts"]
    riders = {}
    for row in ws_enr.iter_rows(min_row=2, values_only=True):
        if row[0]:
            riders[str(row[0])] = (float(row[2] or 0.0), float(row[3] or 0.0))
    ws_sch = wb_dr["Monthly_DR_Schedule"]
    dr_rate_by_mo = {}
    for row in ws_sch.iter_rows(min_row=2, values_only=True):
        if row[0]:
            dr_rate_by_mo[str(row[0])] = float(row[1]) * float(row[2])

    # 4. Monthly CPNode LMPs from XML
    xml_root = ET.parse(os.path.join(tdir, "miso_node_lmp_monthly_2027.xml")).getroot()
    lmp_month = {}
    for el in xml_root.findall("./MonthlyAverages/Month"):
        lmp_month[el.attrib["billing_month"]] = float(el.attrib["avg_lmp_usd_mwh"])

    # 5. Legacy NEM rollover credit bank journal (H2 2027)
    bank_by_acct_mo = {}
    with open(os.path.join(tdir, "nem_credit_bank_journal_2027.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ym = row["billing_month"]
            if ym in H2_MONTHS:
                bank_by_acct_mo[(row["account_id"], ym)] = (
                    float(row["bank_deposit_mwh"]),
                    float(row["bank_redemption_mwh"]),
                )

    # 6. Process H2 2027 DER billing ledger
    edg_export_mwh = 0.0
    nem_bank_adj_mwh = 0.0
    edg_credit_usd = 0.0
    nem_bank_usd = 0.0
    der_net_mwh = 0.0
    dr_pf_stripped_usd = 0.0
    monthly_summary = {ym: {
        "lmp": lmp_month[ym], "bundled_usd": 0.0, "non_export_usd": 0.0,
        "edg_usd": 0.0, "edg_mwh": 0.0, "nem_dep_mwh": 0.0, "nem_red_mwh": 0.0, "nem_usd": 0.0,
    } for ym in H2_MONTHS}
    edg_acct_mo_est = {}
    regime_counts = {"PURPA_QF": 0, "Post2022_EDG": 0, "Forfeited_EDG": 0, "Legacy_NEM": 0}
    for aid, p in permits.items():
        if p["purpa_qf"]:
            regime_counts["PURPA_QF"] += 1
        elif not p["pre_2022"]:
            regime_counts["Post2022_EDG"] += 1
        elif aid in forfeit_ym:
            regime_counts["Forfeited_EDG"] += 1
        else:
            regime_counts["Legacy_NEM"] += 1

    with open(os.path.join(tdir, "der_billing_ledger_2026_2028.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ym = row["billing_month"]
            if ym not in H2_MONTHS:
                continue
            aid = row["account_id"]
            p = permits[aid]
            billed = float(row["billed_mwh"])
            tot_cred = float(row["total_rider_credit_usd"])
            ms = monthly_summary[ym]
            ms["bundled_usd"] += tot_cred

            if p["purpa_qf"]:
                der_net_mwh += billed
                continue

            is_edg = (not p["pre_2022"]) or (aid in forfeit_ym and ym >= forfeit_ym[aid])
            if is_edg:
                dr_kw, pf_usd = riders.get(aid, (0.0, 0.0))
                non_exp = dr_kw * dr_rate_by_mo[ym] + pf_usd
                pure_edg_usd = max(0.0, tot_cred - non_exp)
                exp_mwh = pure_edg_usd / (1.25 * lmp_month[ym])
                edg_export_mwh += exp_mwh
                edg_credit_usd += pure_edg_usd
                dr_pf_stripped_usd += non_exp
                der_net_mwh += billed - exp_mwh
                edg_acct_mo_est[(aid, ym)] = exp_mwh
                ms["non_export_usd"] += non_exp
                ms["edg_usd"] += pure_edg_usd
                ms["edg_mwh"] += exp_mwh
            else:
                dep, red = bank_by_acct_mo.get((aid, ym), (0.0, 0.0))
                b_adj = red - dep
                nem_bank_adj_mwh += b_adj
                b_usd = b_adj * p["retail_rate"]
                nem_bank_usd += b_usd
                der_net_mwh += billed + b_adj
                ms["nem_dep_mwh"] += dep
                ms["nem_red_mwh"] += red
                ms["nem_usd"] += b_usd

    # 7. Cross-check active EDG months against the 41-site engineering inverter telemetry sample
    tel_est = 0.0
    tel_meas = 0.0
    tel_sites = set()
    with open(os.path.join(tdir, "der_inverter_telemetry_log_2027.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            tel_sites.add(rec["account_id"])
            key = (rec["account_id"], rec["billing_month"])
            if key in edg_acct_mo_est:
                tel_est += edg_acct_mo_est[key]
                tel_meas += float(rec["measured_reverse_export_mwh"])
    tel_err_pct = 100.0 * abs(tel_est - tel_meas) / max(1.0, tel_meas)

    return {
        "edg_export_mwh": edg_export_mwh,
        "nem_bank_adj_mwh": nem_bank_adj_mwh,
        "edg_credit_usd": edg_credit_usd,
        "nem_bank_usd": nem_bank_usd,
        "settlement_usd": edg_credit_usd + nem_bank_usd,
        "der_net_mwh": der_net_mwh,
        "dr_pf_stripped_usd": dr_pf_stripped_usd,
        "regime_counts": regime_counts,
        "forfeit_counts": forfeit_counts,
        "monthly_summary": monthly_summary,
        "telemetry_sites": len(tel_sites),
        "telemetry_edg_err_pct": tel_err_pct,
    }


def _solve_ac_nr(p_pq_mw, q_pq_mvar, branches, outage_mask, v_slack=1.025, n_iter=10):
    """Vectorized 7-bus AC Newton-Raphson power flow across all H2 2027 operating hours."""
    T, n_pq = p_pq_mw.shape
    nb = n_pq + 1
    E = len(branches)
    r_pu = np.array([b[2] for b in branches], dtype=float)[None, :] / Z_BASE_OHM
    x_pu = np.array([b[3] for b in branches], dtype=float)[None, :] / Z_BASE_OHM
    z2 = r_pu * r_pu + x_pu * x_pu
    g_e = (r_pu / z2) * (~outage_mask)
    b_e = (-x_pu / z2) * (~outage_mask)

    G = np.zeros((T, nb, nb), dtype=float)
    B = np.zeros((T, nb, nb), dtype=float)
    for e_i, (i, j, _, _) in enumerate(branches):
        ge, be = g_e[:, e_i], b_e[:, e_i]
        G[:, i, i] += ge
        G[:, j, j] += ge
        G[:, i, j] -= ge
        G[:, j, i] -= ge
        B[:, i, i] += be
        B[:, j, j] += be
        B[:, i, j] -= be
        B[:, j, i] -= be

    p_spec = -p_pq_mw / S_BASE_MVA
    q_spec = -q_pq_mvar / S_BASE_MVA
    V = np.full((T, nb), float(v_slack), dtype=float)
    th = np.zeros((T, nb), dtype=float)

    for _ in range(n_iter):
        dth = th[:, :, None] - th[:, None, :]
        cos_d, sin_d = np.cos(dth), np.sin(dth)
        VV = V[:, :, None] * V[:, None, :]
        P_all = np.sum(VV * (G * cos_d + B * sin_d), axis=2)
        Q_all = np.sum(VV * (G * sin_d - B * cos_d), axis=2)
        mis_p = p_spec - P_all[:, 1:]
        mis_q = q_spec - Q_all[:, 1:]
        if max(float(np.max(np.abs(mis_p))), float(np.max(np.abs(mis_q)))) < 1e-10:
            break
        J = np.zeros((T, 2 * n_pq, 2 * n_pq), dtype=float)
        for a in range(n_pq):
            i = a + 1
            for b in range(n_pq):
                k = b + 1
                if i == k:
                    J[:, a, b] = -Q_all[:, i] - B[:, i, i] * V[:, i] ** 2
                    J[:, a, n_pq + b] = P_all[:, i] / V[:, i] + G[:, i, i] * V[:, i]
                    J[:, n_pq + a, b] = P_all[:, i] - G[:, i, i] * V[:, i] ** 2
                    J[:, n_pq + a, n_pq + b] = Q_all[:, i] / V[:, i] - B[:, i, i] * V[:, i]
                else:
                    vv = V[:, i] * V[:, k]
                    c_ik, s_ik = cos_d[:, i, k], sin_d[:, i, k]
                    J[:, a, b] = vv * (G[:, i, k] * s_ik - B[:, i, k] * c_ik)
                    J[:, a, n_pq + b] = V[:, i] * (G[:, i, k] * c_ik + B[:, i, k] * s_ik)
                    J[:, n_pq + a, b] = -vv * (G[:, i, k] * c_ik + B[:, i, k] * s_ik)
                    J[:, n_pq + a, n_pq + b] = V[:, i] * (G[:, i, k] * s_ik - B[:, i, k] * c_ik)
        rhs = np.concatenate([mis_p, mis_q], axis=1)
        dx = np.linalg.solve(J, rhs[:, :, None])[:, :, 0]
        th[:, 1:] += dx[:, :n_pq]
        V[:, 1:] = np.clip(V[:, 1:] + dx[:, n_pq:], 0.88, 1.10)

    Vc = V * np.exp(1j * th)
    br_p = np.zeros((T, E), dtype=float)
    br_q = np.zeros((T, E), dtype=float)
    br_loss = np.zeros((T, E), dtype=float)
    for e_i, (i, j, _, _) in enumerate(branches):
        ye = g_e[:, e_i] + 1j * b_e[:, e_i]
        I_ij = (Vc[:, i] - Vc[:, j]) * ye
        I_ji = (Vc[:, j] - Vc[:, i]) * ye
        S_ij = Vc[:, i] * np.conj(I_ij) * S_BASE_MVA
        S_ji = Vc[:, j] * np.conj(I_ji) * S_BASE_MVA
        br_p[:, e_i] = S_ij.real
        br_q[:, e_i] = S_ij.imag
        br_loss[:, e_i] = (S_ij + S_ji).real
    return np.sum(br_loss, axis=1), V, br_p, br_q


def run_ac_subtransmission_losses(tdir):
    """Solve hourly 7-bus, 9-branch 69 kV AC Newton-Raphson losses and FERC incremental co-op wheeling cost."""
    wb_net = load_workbook(os.path.join(tdir, "subtransmission_network_register.xlsx"), data_only=False)
    ws_bus = wb_net["Bus_Register"]
    v_slack = 1.025
    n_bus = 0
    for row in ws_bus.iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            n_bus += 1
            if str(row[3]).strip().upper() == "SLACK":
                v_slack = float(row[4])

    ws_br = wb_net["Branch_Impedances"]
    branches = []
    branch_id_to_idx = {}
    for row in ws_br.iter_rows(min_row=2, values_only=True):
        if row[0]:
            branch_id_to_idx[str(row[0])] = len(branches)
            branches.append((int(row[1]), int(row[2]), float(row[5]), float(row[6])))
    n_pq = n_bus - 1

    # Load hourly native PQ bus loads
    p_nat = np.full((N_H2_HOURS, n_pq), np.nan, dtype=float)
    q_nat = np.full((N_H2_HOURS, n_pq), np.nan, dtype=float)
    with open(os.path.join(tdir, "substation_69kv_bus_loads_2027.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            hi = _est_hour_index(row["operating_ts_local"])
            if hi is not None:
                j = int(row["bus_idx"]) - 1
                p_nat[hi, j] = float(row["native_load_mw"])
                q_nat[hi, j] = float(row["native_reactive_mvar"])

    # Load hourly wheeling interchange (Wildcat Creek Co-op at bus 4, Meadow Lake Wind at bus 6)
    p_coop = np.full(N_H2_HOURS, np.nan, dtype=float)
    q_coop = np.full(N_H2_HOURS, np.nan, dtype=float)
    p_wind = np.full(N_H2_HOURS, np.nan, dtype=float)
    q_wind = np.full(N_H2_HOURS, np.nan, dtype=float)
    with open(os.path.join(tdir, "wheeling_interchange_2027.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            hi = _est_hour_index(row["operating_ts_local"])
            if hi is None:
                continue
            if row["interchange_party"] == "Wildcat_Creek_Coop":
                p_coop[hi] = float(row["active_power_mw"])
                q_coop[hi] = float(row["reactive_power_mvar"])
            elif row["interchange_party"] == "Meadow_Lake_Wind_IPP":
                p_wind[hi] = float(row["active_power_mw"])
                q_wind[hi] = float(row["reactive_power_mvar"])

    # Linearly interpolate organic ~2.3% SCADA RTU dropouts
    idx_all = np.arange(N_H2_HOURS)
    obs_mask = ~np.isnan(p_coop)
    for j in range(n_pq):
        ok = ~np.isnan(p_nat[:, j])
        p_nat[~ok, j] = np.interp(idx_all[~ok], idx_all[ok], p_nat[ok, j])
        q_nat[~ok, j] = np.interp(idx_all[~ok], idx_all[ok], q_nat[ok, j])
    for arr in (p_coop, q_coop, p_wind, q_wind):
        ok = ~np.isnan(arr)
        arr[~ok] = np.interp(idx_all[~ok], idx_all[ok], arr[ok])

    # Dynamic 69 kV outage topology mask
    outage_mask = np.zeros((N_H2_HOURS, len(branches)), dtype=bool)
    h2_start = dt.datetime(2027, 7, 1, 0, 0, 0, tzinfo=EST_TZ)
    with open(os.path.join(tdir, "subtransmission_breaker_outages_2027.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if float(row["voltage_kv"]) < 60.0 or row["breaker_state"].strip().upper() != "OPEN":
                continue
            aid = row["asset_id"].strip()
            if aid not in branch_id_to_idx:
                continue
            e_i = branch_id_to_idx[aid]
            t0 = dt.datetime.fromisoformat(row["outage_start_est"]).astimezone(EST_TZ)
            t1 = dt.datetime.fromisoformat(row["outage_end_est"]).astimezone(EST_TZ)
            h0 = max(0, int((t0 - h2_start).total_seconds() // 3600))
            h1 = min(N_H2_HOURS, int(math.ceil((t1 - h2_start).total_seconds() / 3600.0)))
            if h1 > h0:
                outage_mask[h0:h1, e_i] = True

    # Hourly MISO Lafayette North LMP from XML
    xml_root = ET.parse(os.path.join(tdir, "miso_node_lmp_monthly_2027.xml")).getroot()
    lmp_hr = np.zeros(N_H2_HOURS, dtype=float)
    for el in xml_root.findall("./HourlySettlementLMP/Hour"):
        hi = _est_hour_index(el.attrib["est_timestamp"])
        if hi is not None:
            lmp_hr[hi] = float(el.attrib["lmp_usd_mwh"])

    # Coupled AC Newton-Raphson: Full (Native + Co-op + Wind) vs Counterfactual (Native + Wind)
    p_full, q_full = p_nat.copy(), q_nat.copy()
    p_full[:, 3] += p_coop
    q_full[:, 3] += q_coop
    p_full[:, 5] += p_wind
    q_full[:, 5] += q_wind

    p_nc, q_nc = p_nat.copy(), q_nat.copy()
    p_nc[:, 5] += p_wind
    q_nc[:, 5] += q_wind

    loss_full, V_ac, br_p, br_q = _solve_ac_nr(p_full, q_full, branches, outage_mask, v_slack=v_slack)
    loss_nc, _, _, _ = _solve_ac_nr(p_nc, q_nc, branches, outage_mask, v_slack=v_slack)
    inc_coop_mw = loss_full - loss_nc
    inc_coop_cost = inc_coop_mw * lmp_hr

    # Verify branch MVA against 2 monitored SCADA tie lines (BR-02 & BR-05)
    mon_obs_mva = []
    mon_pred_mva = []
    with open(os.path.join(tdir, "scada_69kv_tie_monitors_2027.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            hi = _est_hour_index(row["operating_ts_local"])
            if hi is None:
                continue
            e_i = branch_id_to_idx[row["branch_id"]]
            mon_obs_mva.append(math.hypot(float(row["flow_p_from_mw"]), float(row["flow_q_from_mvar"])))
            mon_pred_mva.append(math.hypot(float(br_p[hi, e_i]), float(br_q[hi, e_i])))
    obs_arr = np.array(mon_obs_mva)
    pred_arr = np.array(mon_pred_mva)
    scada_mae_pct = float(100.0 * np.mean(np.abs(pred_arr - obs_arr)) / np.mean(obs_arr))

    # Monthly 69 kV summary
    monthly = {}
    h_cur = 0
    for ym, nd in zip(H2_MONTHS, H2_MONTH_DAYS):
        h_nxt = h_cur + nd * 24
        monthly[ym] = {
            "loss_full_mwh": float(np.sum(loss_full[h_cur:h_nxt])),
            "loss_nc_mwh": float(np.sum(loss_nc[h_cur:h_nxt])),
            "inc_coop_mwh": float(np.sum(inc_coop_mw[h_cur:h_nxt])),
            "inc_coop_cost_usd": float(np.sum(inc_coop_cost[h_cur:h_nxt])),
            "scada_coop_mwh": float(np.sum(p_coop[h_cur:h_nxt])),
        }
        h_cur = h_nxt

    return {
        "total_69kv_loss_mwh": float(np.sum(loss_full)),
        "no_coop_69kv_loss_mwh": float(np.sum(loss_nc)),
        "inc_coop_loss_mwh": float(np.sum(inc_coop_mw)),
        "inc_coop_cost_usd": float(np.sum(inc_coop_cost)),
        "vmin_pu": float(np.min(V_ac)),
        "vmax_pu": float(np.max(V_ac)),
        "scada_obs_hours": int(np.sum(obs_mask)),
        "scada_monitor_mae_pct": scada_mae_pct,
        "monthly": monthly,
    }


def run_conformance_etl(input_dir, output_csv=None):
    miso = load_miso_s105(input_dir)
    s1 = run_retail_calendarization(input_dir)
    s2 = run_der_tariff_reconciliation(input_dir)
    s3 = run_ac_subtransmission_losses(input_dir)

    pca_rate = (
        (miso["net_wholesale_cost_usd"] + s2["settlement_usd"] - s3["inc_coop_cost_usd"])
        / s1["total_retail_mwh"]
        - EMBEDDED_BASE_PCA_RATE
    )
    der_shift_pct = 100.0 * s2["settlement_usd"] / s1["total_retail_rev_usd"]
    coop_surcharge = s3["inc_coop_cost_usd"] / miso["coop_wheeling_mwh"]
    ufe_mwh = (
        miso["net_native_supply_mwh"]
        - s1["total_retail_mwh"]
        - s2["der_net_mwh"]
        - s3["total_69kv_loss_mwh"]
        - miso["cert_12kv_loss_mwh"]
    )
    ufe_pct = 100.0 * ufe_mwh / miso["net_native_supply_mwh"]

    pca_action = (
        "File FAC Refund Credit" if pca_rate < -1.00
        else ("File FAC Surcharge" if pca_rate >= 1.00 else "Routine Rollover / Hold")
    )
    der_action = "Trigger IURC DER Re-Pricing" if der_shift_pct >= 2.25 else "Retain Standard SEA 309 Recovery"
    coop_action = "Invoke FERC Incremental-Loss Addendum" if coop_surcharge >= 2.35 else "Retain Base OATT Schedule"
    ufe_action = (
        "Trigger Metering Accuracy Review" if ufe_pct < 1.00
        else ("Trigger Mandatory IURC Distribution Audit" if ufe_pct >= 3.00 else "Conformed / No Audit")
    )

    rows = [
        ("Control_Total", "MISO_S105_NET_NATIVE_SUPPLY", "Conformed H2 2027 MISO S105 Net Native Wholesale Supply",
         "%.1f" % miso["net_native_supply_mwh"], "MWh", "S105 Final EST 4,416h", "Verified"),
        ("Control_Total", "MISO_S105_WHOLESALE_COST", "Conformed H2 2027 MISO S105 Wholesale Energy Cost",
         "%.2f" % miso["net_wholesale_cost_usd"], "USD", "S105 Final EST 4,416h", "Verified"),
        ("Control_Total", "CERT_12KV_FEEDER_LOSS", "Certified 12.47 kV Distribution Feeder Technical Losses (3.42%)",
         "%.1f" % miso["cert_12kv_loss_mwh"], "MWh", "3.42% of Net Native Supply", "Verified"),
        ("Control_Total", "METERED_COOP_WHEELING", "Metered H2 2027 Wildcat Creek Co-op Wheeling Volume",
         "%.1f" % miso["coop_wheeling_mwh"], "MWh", "S105 Revenue Tie Meter", "Verified"),
        ("Retail_Calendarization", "S1_RES_HEAT_BND", "H2 2027 Boundary-Cycle Retail Accrual - Res_ElecHeat",
         "%.1f" % s1["res_heat_bnd_mwh"], "MWh", "Rate-Class AMI Daily Profile", "Conformed"),
        ("Retail_Calendarization", "S1_IND_SHIFT_BND", "H2 2027 Boundary-Cycle Retail Accrual - Ind_ThreeShift",
         "%.1f" % s1["ind_shift_bnd_mwh"], "MWh", "Rate-Class AMI Daily Profile", "Conformed"),
        ("Retail_Calendarization", "S1_TOTAL_BND", "H2 2027 Total Boundary-Cycle Standard Retail Accrual",
         "%.1f" % s1["total_bnd_mwh"], "MWh", "67 Staggered CIS Routes", "Conformed"),
        ("Retail_Calendarization", "TOTAL_CALENDARIZED_RETAIL_MWH", "H2 2027 Total Calendarized Standard Retail Energy Sales",
         "%.1f" % s1["total_retail_mwh"], "MWh", "In-Period + Calendarized Boundary", "Conformed"),
        ("Retail_Calendarization", "TOTAL_CALENDARIZED_RETAIL_REV", "H2 2027 Total Calendarized Standard Retail Energy Revenue",
         "%.2f" % s1["total_retail_rev_usd"], "USD", "Class-Tariff Weighted Revenue", "Conformed"),
        ("DER_Tariff_Accounting", "S2_EDG_EXPORT_MWH", "H2 2027 Reconciled Gross Hourly EDG Grid Exports",
         "%.1f" % s2["edg_export_mwh"], "MWh", "Cause 46182 Unbundled 1.25x LMP", "Conformed"),
        ("DER_Tariff_Accounting", "S2_NEM_BANK_ADJ_MWH", "H2 2027 Legacy NEM Net Credit-Bank Redemption",
         "%.1f" % s2["nem_bank_adj_mwh"], "MWh", "Redemptions minus Deposits", "Conformed"),
        ("DER_Tariff_Accounting", "S2_DER_SETTLEMENT_USD", "H2 2027 Cause 46182 DER Tariff Settlement Liability",
         "%.2f" % s2["settlement_usd"], "USD", "EDG Credits + Retail-Valued NEM Bank", "Conformed"),
        ("DER_Tariff_Accounting", "DER_NET_GRID_DELIVERY_MWH", "H2 2027 Reconciled DER Portfolio Net Grid Delivery",
         "%.1f" % s2["der_net_mwh"], "MWh", "318 DER Accounts", "Conformed"),
        ("AC_Subtransmission", "S3_TOTAL_69KV_LOSS_MWH", "H2 2027 Total 69 kV Subtransmission Physical AC Losses",
         "%.1f" % s3["total_69kv_loss_mwh"], "MWh", "7-Bus 9-Branch AC Newton-Raphson", "Conformed"),
        ("AC_Subtransmission", "S3_COOP_INC_LOSS_MWH", "H2 2027 FERC Order 888 Incremental Co-op Wheeling Losses",
         "%.1f" % s3["inc_coop_loss_mwh"], "MWh", "Full AC Loss minus Without-Coop", "Conformed"),
        ("AC_Subtransmission", "S3_COOP_INC_COST_USD", "H2 2027 Hourly-LMP Incremental Co-op Wheeling Loss Cost",
         "%.2f" % s3["inc_coop_cost_usd"], "USD", "Hourly Incremental Loss x CPNode LMP", "Conformed"),
        ("Energy_Balance", "AGENCY_NATIVE_UFE_MWH", "H2 2027 Reconciled Agency Native Unaccounted-For Energy",
         "%.1f" % ufe_mwh, "MWh", "First-Law Energy Balance Residual", "Conformed"),
        ("Statutory_Determination", "PCA_Tracker_Rate", "FY2028 Power-Cost Adjustment Tracker Rate Variance",
         "%.4f" % pca_rate, "USD/MWh", "[-1.00, +1.00] USD/MWh Deadband", pca_action),
        ("Statutory_Determination", "DER_Cost_Shift_Ratio", "FY2028 SEA 309 DER Tariff Cost-Shift Ratio",
         "%.4f" % der_shift_pct, "Percent", ">= 2.25% Re-Pricing Cap", der_action),
        ("Statutory_Determination", "Coop_Wheeling_Loss_Surcharge", "FY2028 FERC Wildcat Creek Incremental Wheeling Loss Surcharge",
         "%.4f" % coop_surcharge, "USD/MWh", ">= 2.35 USD/MWh Reopener", coop_action),
        ("Statutory_Determination", "Agency_Native_UFE_Rate", "FY2028 Agency Native Unaccounted-For Energy Rate",
         "%.4f" % ufe_pct, "Percent", "[1.00%, 3.00%] Audit Deadband", ufe_action),
    ]

    if output_csv:
        os.makedirs(os.path.dirname(os.path.abspath(output_csv)), exist_ok=True)
        with open(output_csv, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["section", "metric_code", "description", "value", "unit", "basis_or_trigger", "status_or_determination"])
            w.writerows(rows)

    return {
        "miso": miso,
        "s1": s1,
        "s2": s2,
        "s3": s3,
        "ufe_mwh": ufe_mwh,
        "determinations": {
            "PCA_Tracker_Rate": {"value": pca_rate, "action": pca_action},
            "DER_Cost_Shift_Ratio": {"value": der_shift_pct, "action": der_action},
            "Coop_Wheeling_Loss_Surcharge": {"value": coop_surcharge, "action": coop_action},
            "Agency_Native_UFE_Rate": {"value": ufe_pct, "action": ufe_action},
        },
        "rows": rows,
    }


def main():
    ap = argparse.ArgumentParser(description="WBMPA H2 2027 IURC Cause 46182 Conformance ETL")
    ap.add_argument("--input", default="target", help="Folder containing operational extracts")
    ap.add_argument("--output", default="wbmpa_h2_2027_filing_conformance.csv", help="Output conformance CSV path")
    args = ap.parse_args()
    res = run_conformance_etl(args.input, args.output)
    det = res["determinations"]
    print("WBMPA H2 2027 Conformance ETL complete -> %s" % args.output)
    print("  PCA_Tracker_Rate:             $%+.2f/MWh -> %s" % (det["PCA_Tracker_Rate"]["value"], det["PCA_Tracker_Rate"]["action"]))
    print("  DER_Cost_Shift_Ratio:          %.2f%%     -> %s" % (det["DER_Cost_Shift_Ratio"]["value"], det["DER_Cost_Shift_Ratio"]["action"]))
    print("  Coop_Wheeling_Loss_Surcharge:  $%.2f/MWh  -> %s" % (det["Coop_Wheeling_Loss_Surcharge"]["value"], det["Coop_Wheeling_Loss_Surcharge"]["action"]))
    print("  Agency_Native_UFE_Rate:        %.2f%%     -> %s" % (det["Agency_Native_UFE_Rate"]["value"], det["Agency_Native_UFE_Rate"]["action"]))


if __name__ == "__main__":
    main()
