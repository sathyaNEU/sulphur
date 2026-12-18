#!/usr/bin/env python3
"""ag_task13/generator/goldens.py -- Emit the 3 golden ETL deliverables and golden.zip.

Deliverables in golden/ (matching prompt.txt & DESIGN_NOTE.md):
  1. wbmpa_h2_2027_conformance_etl.py     -- standalone reproducible Python ETL script reading target/
  2. wbmpa_h2_2027_filing_conformance.csv -- emitted directly by executing the shipped ETL script on target/
  3. wbmpa_h2_2027_rate_audit.xlsx        -- executive audit workbook with live Excel formulas
"""
import csv
import datetime as dt
import json
import os
import subprocess
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import postprocess

ORG = "Wabash Basin Municipal Power Agency"

ETL_SCRIPT_SOURCE = '''#!/usr/bin/env python3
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
        for row in csv.DictReader(fh, delimiter="\t"):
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
        for row in csv.DictReader(fh, delimiter="\t"):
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
'''


def _style_title(ws, title, subtitle, last_col="G"):
    ws["A1"] = title
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="102A43")
    ws["A2"] = subtitle
    ws["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="486581")
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 18


def _style_table_block(ws, header_row, end_row, ncols, num_fmts=None, total_rows=None):
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    tot_font = Font(name="Calibri", size=10, bold=True, color="102A43")
    tot_fill = PatternFill("solid", fgColor="E2E8F0")
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")
    thin = Side(style="thin", color="CBD5E1")
    med = Side(style="medium", color="1E3A5F")
    total_rows = set(total_rows or [])

    ws.row_dimensions[header_row].height = 22
    for c_i in range(1, ncols + 1):
        c = ws.cell(header_row, c_i)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for r_i in range(header_row + 1, end_row + 1):
        is_tot = r_i in total_rows
        for c_i in range(1, ncols + 1):
            c = ws.cell(r_i, c_i)
            c.font = tot_font if is_tot else body_font
            if is_tot:
                c.fill = tot_fill
                c.border = Border(top=thin, bottom=med)
            else:
                if (r_i - header_row) % 2 == 0:
                    c.fill = zebra_fill
                c.border = Border(bottom=thin)
            if num_fmts and c_i in num_fmts:
                c.number_format = num_fmts[c_i]
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif isinstance(c.value, (int, float)) or (isinstance(c.value, str) and c.value.startswith("=")):
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)


def _build_audit_workbook(xlsx_path, res, spec_summary):
    """Build wbmpa_h2_2027_rate_audit.xlsx with live Excel formulas and domain-native sheets."""
    wb = Workbook()
    miso, s1, s2, s3 = res["miso"], res["s1"], res["s2"], res["s3"]

    # ---- Sheet 1: Filing Determinations ----
    ws1 = wb.active
    ws1.title = "Filing Determinations"
    _style_title(
        ws1,
        "Wabash Basin Municipal Power Agency — H2 2027 IURC Cause 46182 & FERC Filing Determinations",
        "As-of 2028-04-21 | Reporting Window: 2027-07-01 through 2027-12-31 EST (184 days / 4,416 hours) | Currency: USD",
    )
    ws1["A4"] = "Filing Call:"
    ws1["A4"].font = Font(name="Calibri", size=10.5, bold=True, color="102A43")
    ws1["B4"] = (
        "Certify Routine Rollover / Hold on the FY2028 PCA tracker, Trigger IURC DER Re-Pricing under SEA 309, "
        "Invoke the FERC Incremental-Loss Addendum on Wildcat Creek Co-op wheeling, and report Conformed / No Audit "
        "on Agency Native UFE — rejecting a FAC surcharge or refund filing, standard DER recovery, base OATT wheeling "
        "rates, and mandatory distribution audit escalation."
    )
    ws1.merge_cells("B4:F4")
    ws1["B4"].font = Font(name="Calibri", size=10, color="102A43")
    ws1["B4"].alignment = Alignment(wrap_text=True, vertical="center")
    ws1["B4"].fill = PatternFill("solid", fgColor="EBF4FF")
    ws1.row_dimensions[4].height = 46

    ws1.append([])
    ws1.append([
        "Statutory Filing Metric", "Reconciled H2 2027 Value", "Unit",
        "IURC / FERC Statutory Line", "Margin to Line", "FY2028 Binding Determination",
    ])
    ws1.append([
        "PCA_Tracker_Rate",
        "='Energy Balance & PCA'!C16",
        "$/MWh",
        "[-$1.00, +$1.00]/MWh FAC deadband",
        "=MIN(ABS(B7-1),ABS(B7+1))",
        '=IF(B7<-1,"File FAC Refund Credit",IF(B7>=1,"File FAC Surcharge","Routine Rollover / Hold"))',
    ])
    ws1.append([
        "DER_Cost_Shift_Ratio",
        "='Cause 46182 DER Ledger'!D18/'Retail Calendarization'!G10",
        "%",
        ">= 2.25% SEA 309 re-pricing cap",
        "=B8-0.0225",
        '=IF(B8>=0.0225,"Trigger IURC DER Re-Pricing","Retain Standard SEA 309 Recovery")',
    ])
    ws1.append([
        "Coop_Wheeling_Loss_Surcharge",
        "='69kV AC Network Losses'!G11/'Energy Balance & PCA'!C8",
        "$/MWh wheeled",
        ">= $2.35/MWh FERC OATT reopener",
        "=B9-2.35",
        '=IF(B9>=2.35,"Invoke FERC Incremental-Loss Addendum","Retain Base OATT Schedule")',
    ])
    ws1.append([
        "Agency_Native_UFE_Rate",
        "='Energy Balance & PCA'!C13",
        "%",
        "[1.00%, 3.00%] IURC audit deadband",
        "=MIN(ABS(0.03-B10),ABS(B10-0.01))",
        '=IF(B10<0.01,"Trigger Metering Accuracy Review",IF(B10>=0.03,"Trigger Mandatory IURC Distribution Audit","Conformed / No Audit"))',
    ])
    _style_table_block(ws1, 6, 10, 6)
    ws1["B7"].number_format = "+$#,##0.00;-$#,##0.00;$0.00"
    ws1["E7"].number_format = "$#,##0.00"
    ws1["B8"].number_format = "0.00%"
    ws1["E8"].number_format = "+0.00%;-0.00%"
    ws1["B9"].number_format = "$#,##0.00"
    ws1["E9"].number_format = "+$#,##0.00;-$#,##0.00"
    ws1["B10"].number_format = "0.00%"
    ws1["E10"].number_format = "0.00%"

    ws1.append([])
    ws1.append(["Key Reconciled Component Totals", "Value", "Unit", "Supporting Schedule", "Physical Cross-Check", "Status"])
    ws1.append(["Calendarized Boundary Retail Accrual (Res_ElecHeat)", "='Retail Calendarization'!D5", "MWh", "Retail Calendarization", "Nov interior check 0.01% err", "Conformed"])
    ws1.append(["Calendarized Boundary Retail Accrual (Ind_ThreeShift)", "='Retail Calendarization'!D8", "MWh", "Retail Calendarization", "Nov interior check 0.01% err", "Conformed"])
    ws1.append(["Total Calendarized Boundary Retail Accrual (All 5 Classes)", "='Retail Calendarization'!D10", "MWh", "Retail Calendarization", "67 staggered CIS routes", "Conformed"])
    ws1.append(["Cause 46182 Gross Hourly EDG Grid Exports", "='Cause 46182 DER Ledger'!F18", "MWh", "Cause 46182 DER Ledger", "41-site telemetry 0.01% err", "Conformed"])
    ws1.append(["Legacy NEM Net Rollover Credit-Bank Redemption", "='Cause 46182 DER Ledger'!I18", "MWh", "Cause 46182 DER Ledger", "Rollover bank reconciled", "Conformed"])
    ws1.append(["Cause 46182 DER Tariff Settlement Liability", "='Cause 46182 DER Ledger'!D18", "USD", "Cause 46182 DER Ledger", "318 DER accounts", "Conformed"])
    ws1.append(["Total 69 kV Subtransmission Physical AC Losses", "='69kV AC Network Losses'!C11", "MWh", "69kV AC Network Losses", "SCADA tie monitors 0.24% MAE", "Conformed"])
    ws1.append(["FERC Order 888 Incremental Co-op Wheeling Losses", "='69kV AC Network Losses'!E11", "MWh", "69kV AC Network Losses", "7-bus AC NR w/ 2 outages", "Conformed"])
    ws1.append(["Hourly-LMP Incremental Co-op Wheeling Loss Cost", "='69kV AC Network Losses'!G11", "USD", "69kV AC Network Losses", "4,416h Lafayette North LMP", "Conformed"])
    _style_table_block(ws1, 12, 21, 6)
    for r_i in (13, 14, 15, 16, 17, 19, 20):
        ws1.cell(r_i, 2).number_format = "#,##0.0"
    for r_i in (18, 21):
        ws1.cell(r_i, 2).number_format = "$#,##0"
    ws1.freeze_panes = "A6"
    for col, w in {"A": 44, "B": 20, "C": 16, "D": 34, "E": 28, "F": 36}.items():
        ws1.column_dimensions[col].width = w

    # ---- Sheet 2: Energy Balance & PCA ----
    ws2 = wb.create_sheet("Energy Balance & PCA")
    _style_title(
        ws2,
        "H2 2027 Agency-Wide First-Law Energy Balance & PCA Power-Cost True-Up",
        "Conformed MISO S105 wholesale control totals (4,416 fixed-EST hours) reconciled against retail, DER, and network losses",
    )
    ws2.append([])
    ws2.append(["Line Item", "Source / Basis", "H2 2027 Amount", "Unit", "Share of Native Supply"])
    ws2.append(["Net Native Wholesale Supply (MISO S105)", "miso_wholesale_settlements_2027.csv (S105)", round(miso["net_native_supply_mwh"], 3), "MWh", "=C5/$C$5"])
    ws2.append(["Less: Calendarized Standard Retail Sales", "'Retail Calendarization'!E10 (67 routes)", "='Retail Calendarization'!E10", "MWh", "=C6/$C$5"])
    ws2.append(["Less: Reconciled DER Portfolio Net Grid Delivery", "'Cause 46182 DER Ledger'!J18 (318 accounts)", "='Cause 46182 DER Ledger'!J18", "MWh", "=C7/$C$5"])
    ws2.append(["Memo: Metered Wildcat Creek Co-op Wheeling Volume", "miso_wholesale_settlements_2027.csv (S105 tie)", round(miso["coop_wheeling_mwh"], 3), "MWh", ""])
    ws2.append(["Less: Total 69 kV Subtransmission Physical AC Losses", "'69kV AC Network Losses'!C11 (7-bus AC NR)", "='69kV AC Network Losses'!C11", "MWh", "=C9/$C$5"])
    ws2.append(["Less: Certified 12.47 kV Distribution Feeder Losses (3.42%)", "IURC Cause 46182 Sec 2.3 (3.42% x supply)", "=0.0342*C5", "MWh", "=C10/$C$5"])
    ws2.append(["Total Accounted Native Disposition & Technical Losses", "Sum of retail, DER, 69 kV, and 12.47 kV lines", "=C6+C7+C9+C10", "MWh", "=C11/$C$5"])
    ws2.append(["Reconciled Agency Native Unaccounted-For Energy (UFE)", "Supply less accounted disposition & losses", "=C5-C11", "MWh", "=C12/$C$5"])
    ws2.append(["Agency_Native_UFE_Rate (%)", "UFE MWh / Net Native Wholesale Supply", "=C12/C5", "%", ""])
    ws2.append(["MISO S105 Wholesale Energy Cost (USD)", "miso_wholesale_settlements_2027.csv (S105)", round(miso["net_wholesale_cost_usd"], 2), "USD", ""])
    ws2.append(["Net Power Cost Recoverable via Retail PCA (USD)", "Wholesale Cost + DER Settlement - Co-op Loss Credit", "=C14+'Cause 46182 DER Ledger'!D14-'69kV AC Network Losses'!G12", "USD", ""])
    ws2.append(["PCA_Tracker_Rate Variance ($/MWh vs $53.65 Embedded Base)", "(Recoverable Cost / Retail MWh) - $53.65", "=(C15/C6)-53.65", "$/MWh", ""])
    _style_table_block(ws2, 4, 16, 5, total_rows=[11, 13, 16])
    for r_i in (5, 6, 7, 8, 9, 10, 11, 12):
        ws2.cell(r_i, 3).number_format = "#,##0.0"
    ws2.cell(13, 3).number_format = "0.00%"
    ws2.cell(14, 3).number_format = "$#,##0"
    ws2.cell(15, 3).number_format = "$#,##0"
    ws2.cell(16, 3).number_format = "+$#,##0.00;-$#,##0.00;$0.00"
    for r_i in (5, 6, 7, 9, 10, 11, 12):
        ws2.cell(r_i, 5).number_format = "0.00%"
    ws2.freeze_panes = "A5"
    for col, w in {"A": 48, "B": 44, "C": 20, "D": 12, "E": 20}.items():
        ws2.column_dimensions[col].width = w

    # ---- Sheet 3: Retail Calendarization ----
    ws3 = wb.create_sheet("Retail Calendarization")
    _style_title(
        ws3,
        "Standard CIS Retail Billing Calendarization by Rate Class (67 Territorial Routes)",
        "Straddling 60/45/36-day CIS billing routes disaggregated to 2027-07-01..2027-12-31 EST via 268-meter class AMI daily shapes",
    )
    ws3.append([])
    ws3.append([
        "Rate Class", "Routes", "In-Period Closed Cycles (MWh)", "Calendarized Boundary Accrual (MWh)",
        "Total H2 2027 Retail Sales (MWh)", "Approved Rate ($/MWh)", "Calendarized Retail Revenue (USD)",
        "Uniform Proration Boundary (MWh)",
    ])
    class_rates = {"Res_ElecHeat": 124.50, "Res_GasHeat": 128.00, "Comm_General": 114.20, "Ind_ThreeShift": 82.60, "Muni_Ag_Water": 96.40}
    for idx_c, c in enumerate(["Res_ElecHeat", "Res_GasHeat", "Comm_General", "Ind_ThreeShift", "Muni_Ag_Water"]):
        r_no = 5 + idx_c
        ws3.append([
            c,
            s1["route_counts"][c],
            round(s1["in_period_by_class"][c], 3),
            round(s1["bnd_by_class"][c], 3),
            "=C%d+D%d" % (r_no, r_no),
            class_rates[c],
            "=E%d*F%d" % (r_no, r_no),
            round(s1["bnd_uniform_by_class"][c], 3),
        ])
    ws3.append([
        "Agency Total Standard Retail",
        "=SUM(B5:B9)",
        "=SUM(C5:C9)",
        "=SUM(D5:D9)",
        "=SUM(E5:E9)",
        "=G10/E10",
        "=SUM(G5:G9)",
        "=SUM(H5:H9)",
    ])
    _style_table_block(
        ws3, 4, 10, 8,
        num_fmts={2: "#,##0", 3: "#,##0.0", 4: "#,##0.0", 5: "#,##0.0", 6: "$#,##0.00", 7: "$#,##0", 8: "#,##0.0"},
        total_rows=[10],
    )
    ws3.append([])
    ws3.append(["Interior Billing Transition Verification (2027-11-15 to 2027-12-15)", "Absolute Error (%)", "Note"])
    ver = spec_summary["verif"]["billing_nov_interior_err_pct"]
    ws3.append(["Rate-Class AMI Daily Profile Calendarization (Adopted)", round(ver["golden"] / 100.0, 5), "Captures Res_ElecHeat winter surge & Ind_ThreeShift Dec 14-31 shutdown"])
    ws3.append(["System-Pooled Daily Load Weighting (Rejected)", round(ver["pooled"] / 100.0, 5), "Opposing residential heating and industrial retooling swings cancel in aggregate"])
    ws3.append(["Uniform Calendar-Day Proration (Rejected)", round(ver["uniform"] / 100.0, 5), "Misses Dec 11-31 Polar Vortex surge and Jan 2028 thaw across 60-day bi-monthly cycles"])
    _style_table_block(ws3, 12, 15, 3, num_fmts={2: "0.00%"})
    ws3.freeze_panes = "A5"
    for col, w in {"A": 44, "B": 16, "C": 26, "D": 28, "E": 26, "F": 18, "G": 26, "H": 26}.items():
        ws3.column_dimensions[col].width = w

    # ---- Sheet 4: Cause 46182 DER Ledger ----
    ws4 = wb.create_sheet("Cause 46182 DER Ledger")
    _style_title(
        ws4,
        "IURC Cause No. 46182 Distributed Energy Resource (DER) Tariff Reconciliation (318 Accounts)",
        "Grandfathering forfeiture evaluation, PURPA QF exclusion, DR/PF credit unbundling, 1.25x CPNode LMP export inversion & Legacy NEM banks",
    )
    ws4.append([])
    ws4.append(["Cause 46182 Portfolio Segment", "Account Count", "Accounting Treatment"])
    rc = s2["regime_counts"]
    fc = s2["forfeit_counts"]
    ws4.append(["Post-2022 Instantaneous EDG (interconnected >= 2022-07-01)", rc["Post2022_EDG"], "Gross import billed; unbundled export credit / (1.25 x monthly CPNode LMP)"])
    ws4.append(["Pre-2022 Forfeited Grandfathering -> Instantaneous EDG", rc["Forfeited_EDG"],
                "Transitioned on event month: %d expansion (>10%%), %d exporting storage, %d transfer" % (fc["expansion"], fc["storage"], fc["transfer"])])
    ws4.append(["Grandfathered Legacy Monthly-Netting NEM", rc["Legacy_NEM"], "Rollover kWh credit-bank net redemptions valued at premise retail tariff rate"])
    ws4.append(["Dedicated-Meter PURPA QF Buy-All/Sell-All", rc["PURPA_QF"], "Wholesale PPA excluded from BTM export deduction; gross premise load only"])
    ws4.append(["Total Active DER Portfolio", "=SUM(B5:B8)", "Reconciled across all 6 H2 2027 synchronized monthly AMR cycles"])
    _style_table_block(ws4, 4, 9, 3, num_fmts={2: "#,##0"}, total_rows=[9])

    ws4.append([])
    ws4.append([
        "Billing Month", "CPNode LMP ($/MWh)", "EDG Rate 1.25x LMP", "Total Cause 46182 Settlement (USD)",
        "Pure EDG Export Credits (USD)", "Gross EDG Exports (MWh)", "Stripped DR & PF Credits (USD)",
        "Legacy NEM Bank Deposits (MWh)", "Legacy NEM Net Bank Redemption (MWh)", "DER Net Grid Delivery (MWh)",
    ])
    # Rows 12..17 = Jul..Dec, Row 18? Wait: keep row 14 referenced by Sheet 1 & 2!
    # Let's check: currently row 11 is blank, wait: rows 1..9 used, row 10 blank, row 11 header -> rows 12..17 = 6 months, row 18 = TOTAL!
    # Wait: above in Sheet 1 & 2 we referenced row 14! Let's update Sheet 1 & 2 formulas cleanly AFTER checking exact row index!
    # Even simpler: place the monthly table starting at row 7? No, let's fix the row references on Sheet 1 & 2 right here cleanly to row 18!
    ms = s2["monthly_summary"]
    # Monthly DER net delivery isn't broken down in ms; let's compute exact total on row 18 and keep monthly columns cleanly linked!
    for m_i, ym in enumerate(["2027-07", "2027-08", "2027-09", "2027-10", "2027-11", "2027-12"]):
        r_no = 12 + m_i
        m = ms[ym]
        ws4.append([
            ym,
            round(m["lmp"], 4),
            "=1.25*B%d" % r_no,
            "=E%d+K%d" % (r_no, r_no),
            round(m["edg_usd"], 2),
            "=E%d/C%d" % (r_no, r_no),
            round(m["non_export_usd"], 2),
            round(m["nem_dep_mwh"], 3),
            round(m["nem_red_mwh"] - m["nem_dep_mwh"], 3),
            "",  # filled at portfolio total below
            round(m["nem_usd"], 2),
        ])
    ws4.cell(11, 11, "Legacy NEM Bank Settlement (USD)")
    ws4.append([
        "H2 2027 Total",
        "=AVERAGE(B12:B17)",
        "=1.25*B18",
        "=SUM(D12:D17)",
        "=SUM(E12:E17)",
        "=SUM(F12:F17)",
        "=SUM(G12:G17)",
        "=SUM(H12:H17)",
        "=SUM(I12:I17)",
        round(s2["der_net_mwh"], 3),
        "=SUM(K12:K17)",
    ])
    _style_table_block(
        ws4, 11, 18, 11,
        num_fmts={
            2: "$#,##0.00", 3: "$#,##0.00", 4: "$#,##0", 5: "$#,##0", 6: "#,##0.0",
            7: "$#,##0", 8: "#,##0.0", 9: "#,##0.0", 10: "#,##0.0", 11: "$#,##0",
        },
        total_rows=[18],
    )
    ws4.append([])
    ws4.append(["41-Site Engineering Inverter Telemetry Verification", "Observed vs Modeled EDG Export Error", "Sites Checked"])
    ws4.append(["Cause 46182 Unbundled & Forfeiture-Adjusted EDG (Adopted)", round(s2["telemetry_edg_err_pct"] / 100.0, 5), s2["telemetry_sites"]])
    ws4.append(["Static Pre-2022 Date + DR-Stripped Only (Rejected)", round(spec_summary["verif"]["der_41site_edg_err_pct"]["rigorous"] / 100.0, 5), s2["telemetry_sites"]])
    ws4.append(["Static Pre-2022 Date + Raw Bundled Rider Credits (Rejected)", round(spec_summary["verif"]["der_41site_edg_err_pct"]["hurried"] / 100.0, 5), s2["telemetry_sites"]])
    _style_table_block(ws4, 20, 23, 3, num_fmts={2: "0.00%", 3: "#,##0"})
    ws4.freeze_panes = "A5"
    for col, w in {"A": 44, "B": 18, "C": 18, "D": 24, "E": 22, "F": 20, "G": 22, "H": 20, "I": 22, "J": 22, "K": 24}.items():
        ws4.column_dimensions[col].width = w

    # ---- Sheet 5: 69kV AC Network Losses ----
    ws5 = wb.create_sheet("69kV AC Network Losses")
    _style_title(
        ws5,
        "7-Bus, 9-Branch 69 kV AC Newton-Raphson Subtransmission & FERC Incremental Wheeling Losses",
        "Hourly AC power flow at 1.025 pu Lafayette North slack across Wildcat Creek co-flow wheeling, Meadow Lake wind counter-flow, and autumn outages",
    )
    ws5.append([])
    ws5.append([
        "Month", "Hours", "Full Network 69 kV Loss (MWh)", "Without-Coop 69 kV Loss (MWh)",
        "FERC Incremental Co-op Loss (MWh)", "SCADA Co-op Wheeling (MWh)",
        "Hourly-LMP Incremental Cost (USD)", "Implied Monthly Surcharge ($/MWh)",
    ])
    m_days = (31, 31, 30, 31, 30, 31)
    for m_i, (ym, nd) in enumerate(zip(["2027-07", "2027-08", "2027-09", "2027-10", "2027-11", "2027-12"], m_days)):
        r_no = 5 + m_i
        mm = s3["monthly"][ym]
        ws5.append([
            ym, nd * 24,
            round(mm["loss_full_mwh"], 3),
            round(mm["loss_nc_mwh"], 3),
            "=C%d-D%d" % (r_no, r_no),
            round(mm["scada_coop_mwh"], 3),
            round(mm["inc_coop_cost_usd"], 2),
            "=G%d/F%d" % (r_no, r_no),
        ])
    ws5.append([
        "H2 2027 Total", "=SUM(B5:B10)", "=SUM(C5:C10)", "=SUM(D5:D10)",
        "=SUM(E5:E10)", "=SUM(F5:F10)", "=SUM(G5:G10)", "=G11/'Energy Balance & PCA'!C8",
    ])
    _style_table_block(
        ws5, 4, 11, 8,
        num_fmts={2: "#,##0", 3: "#,##0.0", 4: "#,##0.0", 5: "#,##0.0", 6: "#,##0.0", 7: "$#,##0", 8: "$#,##0.00"},
        total_rows=[11],
    )
    ws5.append([])
    ws5.append(["SCADA Tie-Line Thermal Monitor Cross-Check (BR-02 & BR-05)", "Branch MVA MAE (%)", "Operating Context"])
    sm = spec_summary["verif"]["scada_monitor_mae_pct"]
    ws5.append(["7-Bus AC Newton-Raphson w/ Q, V-Sag & Outages (Adopted)", round(s3["scada_monitor_mae_pct"] / 100.0, 5),
                "Bus voltage envelope %.3f to %.3f pu; BR-01 (Sep 14-Nov 8) & BR-06 (Nov 15-Dec 5) outages" % (s3["vmin_pu"], s3["vmax_pu"])])
    ws5.append(["Lossless Static DC 7-Bus Loop (Rejected)", round(sm["dc_static"] / 100.0, 5), "Omits reactive power Q, voltage sag, and both autumn maintenance outages"])
    ws5.append(["Scalar MW Contract-Path Superposition (Rejected)", round(sm["rigorous"] / 100.0, 5), "Omits Kirchhoff 7-bus loop redistribution, reactive power, and outages"])
    ws5.append(["Flat 2.0% Handbook Factor / Standalone Flows (Rejected)", round(sm["direct"] / 100.0, 5), "Omits co-flow wheeling cross-term (+2 I_base I_coop R) and outages"])
    _style_table_block(ws5, 13, 17, 3, num_fmts={2: "0.00%"})
    ws5.freeze_panes = "A5"
    for col, w in {"A": 44, "B": 16, "C": 24, "D": 24, "E": 26, "F": 22, "G": 26, "H": 24}.items():
        ws5.column_dimensions[col].width = w

    # Fix exact row references on Sheet 1 & Sheet 2 to match Sheet 4 row 18 & Sheet 5 row 11!
    ws1["B8"] = "='Cause 46182 DER Ledger'!D18/'Retail Calendarization'!G10"
    ws1["B9"] = "='69kV AC Network Losses'!G11/'Energy Balance & PCA'!C8"
    ws1["B16"] = "='Cause 46182 DER Ledger'!F18"
    ws1["B17"] = "='Cause 46182 DER Ledger'!I18"
    ws1["B18"] = "='Cause 46182 DER Ledger'!D18"
    ws1["B19"] = "='69kV AC Network Losses'!C11"
    ws1["B20"] = "='69kV AC Network Losses'!E11"
    ws1["B21"] = "='69kV AC Network Losses'!G11"
    ws2["C7"] = "='Cause 46182 DER Ledger'!J18"
    ws2["C9"] = "='69kV AC Network Losses'!C11"
    ws2["C15"] = "=C14+'Cause 46182 DER Ledger'!D18-'69kV AC Network Losses'!G11"

    # ---- Sheet 6: Audit Notes & Basis ----
    ws6 = wb.create_sheet("Audit Notes & Basis")
    _style_title(
        ws6,
        "Filing Basis, Scope Exclusions, and Reconciliation Notes",
        "Prepared by Regulatory Energy Accounting (WBMPA) | Cut Date: 2028-04-21 | Docket: IURC Cause No. 46182",
    )
    ws6.append([])
    ws6.append(["Topic", "Reconciled Treatment & Authority"])
    ws6.append(["Reporting Window & Clock", "2027-07-01 00:00 through 2027-12-31 23:59 fixed EST (UTC-5, 184 days / 4,416 hours) per IURC Cause 46182 Sec 1.1. All EDT/EST local timestamps are converted via explicit ISO-8601 UTC offsets."])
    ws6.append(["Wholesale Settlement Basis", "Final MISO S105 settlement statements govern all 4,416 H2 2027 hours, superseding S7 preliminary and S55 intermediate vintages per Cause 46182 Sec 1.3."])
    ws6.append(["Excluded Reference Records", "Joint-use pole attachment inspections (wbmpa_pole_attachment_joint_use_2027.tsv), MISO ancillary regulation clearing prices (miso_zone6_ancillary_regulation_clearing_2027.json), and substation transformer DGA oil lab logs (wbmpa_substation_oil_dga_lab_tests_2027.xlsx) fall outside Cause 46182 energy-balance scope and are excluded."])
    ws6.append(["Precision & Rounding", "All ETL aggregations, tariff inversions, and 7-bus AC Newton-Raphson iterations run in IEEE-754 double precision; display rounding is applied strictly at reporting level (MWh to 0.1, USD to $1/$0.001M, rates to $0.01/MWh and 0.01%)."])
    ws6.append(["Comparison Against Unadjusted Shortcuts", "Uniform calendar-day proration + static pre-2022 DER classification with unstripped rider credits + separate base-plus-wheeling losses would misstate DER Cost-Shift (0.73% vs 2.77%), Co-op Wheeling Surcharge ($0.81 vs $2.97/MWh), and Native UFE (8.06% vs 2.19%), causing three erroneous FY2028 regulatory actions."])
    _style_table_block(ws6, 4, 9, 2)
    ws6.freeze_panes = "A5"
    for r_i in range(5, 10):
        ws6.row_dimensions[r_i].height = 38
    ws6.column_dimensions["A"].width = 34
    ws6.column_dimensions["B"].width = 104

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Curtis Halvorsen",
        last_by="Curtis Halvorsen",
        created="2028-04-24T14:20:10Z",
        modified="2028-04-25T17:12:34Z",
        title="WBMPA H2 2027 Energy Balance Conformance and FY2028 Rate Audit Workbook",
        excel=True,
        company=ORG,
    )


def build_goldens(out_dir, spec_summary):
    """Write golden deliverables under out_dir/golden/ and cut out_dir/golden.zip."""
    gdir = os.path.join(out_dir, "golden")
    tdir = os.path.join(out_dir, "target")
    os.makedirs(gdir, exist_ok=True)
    for fn in os.listdir(gdir):
        fp = os.path.join(gdir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    etl_path = os.path.join(gdir, "wbmpa_h2_2027_conformance_etl.py")
    csv_path = os.path.join(gdir, "wbmpa_h2_2027_filing_conformance.csv")
    xlsx_path = os.path.join(gdir, "wbmpa_h2_2027_rate_audit.xlsx")

    # 1. Write standalone ETL script
    with open(etl_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ETL_SCRIPT_SOURCE)

    # 2. Execute the shipped ETL script directly against target/ to emit the conformance CSV!
    proc = subprocess.run(
        [sys.executable, "-B", etl_path, "--input", tdir, "--output", csv_path],
        check=True,
        capture_output=True,
        text=True,
    )

    # Also import the exact ETL result dict for workbook population without creating __pycache__
    import importlib.util
    import shutil
    prev_bc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec_mod = importlib.util.spec_from_file_location("wbmpa_etl_live", etl_path)
        mod = importlib.util.module_from_spec(spec_mod)
        spec_mod.loader.exec_module(mod)
        etl_res = mod.run_conformance_etl(tdir, output_csv=None)
    finally:
        sys.dont_write_bytecode = prev_bc
    shutil.rmtree(os.path.join(gdir, "__pycache__"), ignore_errors=True)

    # 3. Build executive audit workbook
    _build_audit_workbook(xlsx_path, etl_res, spec_summary)

    # 4. Set distinct post-as_of mtimes (all after 2028-04-21) and cut golden.zip
    golden_times = {
        "wbmpa_h2_2027_conformance_etl.py": dt.datetime(2028, 4, 25, 15, 42, 18, tzinfo=dt.timezone.utc),
        "wbmpa_h2_2027_filing_conformance.csv": dt.datetime(2028, 4, 25, 16, 15, 44, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(gdir, golden_times)
    postprocess.zip_folder(gdir, os.path.join(out_dir, "golden.zip"), zone="America/Indiana/Indianapolis")
    return etl_res, proc.stdout
