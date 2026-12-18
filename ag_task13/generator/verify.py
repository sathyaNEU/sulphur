#!/usr/bin/env python3
"""ag_task13/generator/verify.py -- Zero-shared-code independent bundle verifier.

Reads ONLY target.zip, golden.zip, and submission.md (imports ZERO code from core.py, pack.py,
goldens.py, or writeup.py), independently recomputes every graded figure and statutory ratio from
scratch, and verifies shipped documents and golden deliverables.
"""
import csv
import datetime as dt
import io
import json
import math
import os
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict

import numpy as np
from openpyxl import load_workbook
from pypdf import PdfReader

TASK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EST = dt.timezone(dt.timedelta(hours=-5))
BASE_DAY = dt.date(2026, 7, 1)
H2_START_DT = dt.datetime(2027, 7, 1, 0, 0, 0, tzinfo=EST)
H2_MONTHS = ("2027-07", "2027-08", "2027-09", "2027-10", "2027-11", "2027-12")
RATES = {
    "Res_ElecHeat": 124.50,
    "Res_GasHeat": 128.00,
    "Comm_General": 114.20,
    "Ind_ThreeShift": 82.60,
    "Muni_Ag_Water": 96.40,
}


def _zbus_ac_pf(p_pq, q_pq, branches, out_mask, v_slack=1.025, s_base=100.0, v_base=69.0):
    """Independent Z-bus complex iterative AC power flow solver (different algorithm from NR!)."""
    T, n_pq = p_pq.shape
    nb = n_pq + 1
    z_base = (v_base ** 2) / s_base
    r_pu = np.array([b[2] for b in branches]) / z_base
    x_pu = np.array([b[3] for b in branches]) / z_base
    y_e = (1.0 / (r_pu + 1j * x_pu))[None, :] * (~out_mask)

    Y = np.zeros((T, nb, nb), dtype=complex)
    for k, (i, j, _, _) in enumerate(branches):
        yk = y_e[:, k]
        Y[:, i, i] += yk
        Y[:, j, j] += yk
        Y[:, i, j] -= yk
        Y[:, j, i] -= yk

    Y_pq = Y[:, 1:, 1:]
    Y_p0 = Y[:, 1:, 0]
    V0 = np.full(T, complex(v_slack, 0.0))
    Vc = np.full((T, n_pq), complex(v_slack, 0.0))
    S_inj = (-p_pq - 1j * q_pq) / s_base
    for _ in range(18):
        I_inj = np.conj(S_inj / Vc)
        rhs = I_inj - Y_p0 * V0[:, None]
        Vc = np.linalg.solve(Y_pq, rhs[:, :, None])[:, :, 0]
    V_all = np.column_stack([V0, Vc])
    losses = np.zeros(T, dtype=float)
    for k, (i, j, _, _) in enumerate(branches):
        yk = y_e[:, k]
        dV = V_all[:, i] - V_all[:, j]
        losses += (np.abs(dV) ** 2 * np.real(yk)) * s_base
    return losses


def main():
    tzip = os.path.join(TASK, "target.zip")
    gzip = os.path.join(TASK, "golden.zip")
    assert os.path.exists(tzip) and os.path.exists(gzip), "Missing target.zip or golden.zip"

    with zipfile.ZipFile(tzip) as zt:
        # 1. Verify governing PDF readback (positive control)
        pdf_bytes = zt.read("iurc_cause_46182_filing_order.pdf")
        pdf_txt = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(pdf_bytes)).pages)
        assert "Cause No. 46182" in pdf_txt and "$53.65/MWh" in pdf_txt and "3.42%" in pdf_txt
        assert "2.25%" in pdf_txt and "$2.35/MWh" in pdf_txt

        # 2. MISO S105 wholesale control totals
        s105_sup = s105_cost = s105_coop = 0.0
        s105_hrs = set()
        for row in csv.DictReader(io.StringIO(zt.read("miso_wholesale_settlements_2027.csv").decode("utf-8"))):
            if row["statement_vintage"] != "S105":
                continue
            dt_est = dt.datetime.fromisoformat(row["operating_ts_local"]).astimezone(EST)
            hi = int((dt_est - H2_START_DT).total_seconds() // 3600)
            if 0 <= hi < 4416:
                s105_hrs.add(hi)
                s105_sup += float(row["net_native_supply_mwh"])
                s105_cost += float(row["wholesale_energy_cost_usd"])
                s105_coop += float(row["metered_coop_wheeling_mwh"])
        assert len(s105_hrs) == 4416, "Expected 4416 S105 hours, got %d" % len(s105_hrs)
        cert_12kv = 0.0342 * s105_sup

        # 3. Independent Step 1 (rate-class AMI calendarization)
        ami_by_cm = defaultdict(lambda: defaultdict(dict))
        for line in zt.read("ami_class_interval_reads_2026_2028.ndjson").decode("utf-8").splitlines():
            rec = json.loads(line)
            d_i = (dt.date.fromisoformat(rec["service_date"]) - BASE_DAY).days
            if 0 <= d_i < 580:
                ami_by_cm[rec["rate_class"]][rec["meter_id"]][d_i] = float(rec["daily_kwh"])
        prof = {}
        for c, meters in ami_by_cm.items():
            s = np.zeros(580)
            n = np.zeros(580)
            for obs in meters.values():
                mu = sum(obs.values()) / len(obs)
                for d_i, v in obs.items():
                    s[d_i] += v / mu
                    n[d_i] += 1.0
            prof[c] = s / np.maximum(1.0, n)

        in_c = defaultdict(float)
        bnd_c = defaultdict(float)
        for row in csv.DictReader(io.StringIO(zt.read("cis_standard_billing_2026_2028.csv").decode("utf-8"))):
            c = row["rate_class"]
            c0 = (dt.date.fromisoformat(row["cycle_start_date"]) - BASE_DAY).days
            c1 = (dt.date.fromisoformat(row["cycle_end_date"]) - BASE_DAY).days + 1
            mwh = float(row["billed_mwh"])
            if c0 >= 365 and c1 <= 549:
                in_c[c] += mwh
            elif c0 < 365 < c1 or c0 < 549 < c1:
                ov0, ov1 = max(c0, 365), min(c1, 549)
                bnd_c[c] += mwh * float(np.sum(prof[c][ov0:ov1]) / np.sum(prof[c][c0:c1]))
        tot_ret_mwh = sum(in_c[c] + bnd_c[c] for c in RATES)
        tot_ret_rev = sum((in_c[c] + bnd_c[c]) * RATES[c] for c in RATES)

        # 4. Independent Step 2 (Cause 46182 DER reconciliation)
        permits = {}
        for row in csv.DictReader(io.StringIO(zt.read("der_interconnection_permits.tsv").decode("utf-8")), delimiter="\t"):
            permits[row["account_id"]] = (
                float(row["retail_rate_usd_mwh"]),
                row["original_interconnection_date"] < "2022-07-01",
                row["purpa_qf_ppa_status"] == "Y",
            )
        forf = {}
        for row in csv.DictReader(io.StringIO(zt.read("der_account_transfers_and_modifications.tsv").decode("utf-8")), delimiter="\t"):
            aid = row["account_id"]
            if aid not in permits or permits[aid][2] or not permits[aid][1]:
                continue
            if float(row["expansion_pct"] or 0.0) > 10.0 or row["grid_export_enabled"] == "Y" or row["event_type"] == "ACCOUNT_HOLDER_TRANSFER":
                ym = row["event_date"][:7]
                if aid not in forf or ym < forf[aid]:
                    forf[aid] = ym
        wb_dr = load_workbook(io.BytesIO(zt.read("commercial_demand_riders_2027.xlsx")), data_only=False)
        dr_enr = {str(r[0]): (float(r[2] or 0.0), float(r[3] or 0.0)) for r in wb_dr["Enrolled_Accounts"].iter_rows(min_row=2, values_only=True) if r[0]}
        dr_mult = {str(r[0]): float(r[1]) * float(r[2]) for r in wb_dr["Monthly_DR_Schedule"].iter_rows(min_row=2, values_only=True) if r[0]}
        xml_root = ET.fromstring(zt.read("miso_node_lmp_monthly_2027.xml"))
        lmp_m = {el.attrib["billing_month"]: float(el.attrib["avg_lmp_usd_mwh"]) for el in xml_root.findall("./MonthlyAverages/Month")}
        lmp_h = np.zeros(4416)
        for el in xml_root.findall("./HourlySettlementLMP/Hour"):
            hi = int((dt.datetime.fromisoformat(el.attrib["est_timestamp"]).astimezone(EST) - H2_START_DT).total_seconds() // 3600)
            if 0 <= hi < 4416:
                lmp_h[hi] = float(el.attrib["lmp_usd_mwh"])
        banks = {}
        for row in csv.DictReader(io.StringIO(zt.read("nem_credit_bank_journal_2027.csv").decode("utf-8"))):
            if row["billing_month"] in H2_MONTHS:
                banks[(row["account_id"], row["billing_month"])] = float(row["bank_redemption_mwh"]) - float(row["bank_deposit_mwh"])

        s2_edg = s2_nem = s2_usd = s2_net = 0.0
        for row in csv.DictReader(io.StringIO(zt.read("der_billing_ledger_2026_2028.csv").decode("utf-8"))):
            ym = row["billing_month"]
            if ym not in H2_MONTHS:
                continue
            aid = row["account_id"]
            rr, pre22, qf = permits[aid]
            b_mwh = float(row["billed_mwh"])
            cred = float(row["total_rider_credit_usd"])
            if qf:
                s2_net += b_mwh
            elif (not pre22) or (aid in forf and ym >= forf[aid]):
                dkw, pfu = dr_enr.get(aid, (0.0, 0.0))
                pure = max(0.0, cred - (dkw * dr_mult[ym] + pfu))
                emwh = pure / (1.25 * lmp_m[ym])
                s2_edg += emwh
                s2_usd += pure
                s2_net += b_mwh - emwh
            else:
                badj = banks.get((aid, ym), 0.0)
                s2_nem += badj
                s2_usd += badj * rr
                s2_net += b_mwh + badj

        # 5. Independent Step 3 using Z-bus complex iterative AC solver!
        wb_net = load_workbook(io.BytesIO(zt.read("subtransmission_network_register.xlsx")), data_only=False)
        br_list = []
        br_map = {}
        for r in wb_net["Branch_Impedances"].iter_rows(min_row=2, values_only=True):
            if r[0]:
                br_map[str(r[0])] = len(br_list)
                br_list.append((int(r[1]), int(r[2]), float(r[5]), float(r[6])))
        p_nat = np.full((4416, 6), np.nan)
        q_nat = np.full((4416, 6), np.nan)
        for row in csv.DictReader(io.StringIO(zt.read("substation_69kv_bus_loads_2027.csv").decode("utf-8"))):
            hi = int((dt.datetime.fromisoformat(row["operating_ts_local"]).astimezone(EST) - H2_START_DT).total_seconds() // 3600)
            if 0 <= hi < 4416:
                j = int(row["bus_idx"]) - 1
                p_nat[hi, j] = float(row["native_load_mw"])
                q_nat[hi, j] = float(row["native_reactive_mvar"])
        p_co = np.full(4416, np.nan)
        q_co = np.full(4416, np.nan)
        p_wi = np.full(4416, np.nan)
        q_wi = np.full(4416, np.nan)
        for row in csv.DictReader(io.StringIO(zt.read("wheeling_interchange_2027.csv").decode("utf-8"))):
            hi = int((dt.datetime.fromisoformat(row["operating_ts_local"]).astimezone(EST) - H2_START_DT).total_seconds() // 3600)
            if 0 <= hi < 4416:
                if row["interchange_party"] == "Wildcat_Creek_Coop":
                    p_co[hi], q_co[hi] = float(row["active_power_mw"]), float(row["reactive_power_mvar"])
                elif row["interchange_party"] == "Meadow_Lake_Wind_IPP":
                    p_wi[hi], q_wi[hi] = float(row["active_power_mw"]), float(row["reactive_power_mvar"])
        ix = np.arange(4416)
        for j in range(6):
            ok = ~np.isnan(p_nat[:, j])
            p_nat[~ok, j] = np.interp(ix[~ok], ix[ok], p_nat[ok, j])
            q_nat[~ok, j] = np.interp(ix[~ok], ix[ok], q_nat[ok, j])
        for arr in (p_co, q_co, p_wi, q_wi):
            ok = ~np.isnan(arr)
            arr[~ok] = np.interp(ix[~ok], ix[ok], arr[ok])
        om = np.zeros((4416, len(br_list)), dtype=bool)
        for row in csv.DictReader(io.StringIO(zt.read("subtransmission_breaker_outages_2027.csv").decode("utf-8"))):
            if float(row["voltage_kv"]) >= 60.0 and row["breaker_state"] == "OPEN" and row["asset_id"] in br_map:
                h0 = max(0, int((dt.datetime.fromisoformat(row["outage_start_est"]).astimezone(EST) - H2_START_DT).total_seconds() // 3600))
                h1 = min(4416, int(math.ceil((dt.datetime.fromisoformat(row["outage_end_est"]).astimezone(EST) - H2_START_DT).total_seconds() / 3600.0)))
                if h1 > h0:
                    om[h0:h1, br_map[row["asset_id"]]] = True

        pf, qf = p_nat.copy(), q_nat.copy()
        pf[:, 3] += p_co
        qf[:, 3] += q_co
        pf[:, 5] += p_wi
        qf[:, 5] += q_wi
        pnc, qnc = p_nat.copy(), q_nat.copy()
        pnc[:, 5] += p_wi
        qnc[:, 5] += q_wi
        lf = _zbus_ac_pf(pf, qf, br_list, om)
        lnc = _zbus_ac_pf(pnc, qnc, br_list, om)
        s3_tot = float(np.sum(lf))
        s3_inc = float(np.sum(lf - lnc))
        s3_usd = float(np.sum((lf - lnc) * lmp_h))

    # 6. Independent Combine ratios
    pca = (s105_cost + s2_usd - s3_usd) / tot_ret_mwh - 53.65
    der_shift = 100.0 * s2_usd / tot_ret_rev
    surch = s3_usd / s105_coop
    ufe = 100.0 * (s105_sup - tot_ret_mwh - s2_net - s3_tot - cert_12kv) / s105_sup

    # 7. Read golden.zip CSV and workbook and verify exact match!
    with zipfile.ZipFile(gzip) as zg:
        g_csv = {r["metric_code"]: float(r["value"]) for r in csv.DictReader(io.StringIO(zg.read("wbmpa_h2_2027_filing_conformance.csv").decode("utf-8")))}
        wb_g = load_workbook(io.BytesIO(zg.read("wbmpa_h2_2027_rate_audit.xlsx")), data_only=False)
        assert wb_g.sheetnames[0] == "Filing Determinations", wb_g.sheetnames
        assert str(wb_g["Filing Determinations"]["B7"].value).startswith("="), "Missing formula in Filing Determinations!B7"

    pairs = [
        ("S1_RES_HEAT_BND", bnd_c["Res_ElecHeat"], g_csv["S1_RES_HEAT_BND"], 2.0),
        ("S1_IND_SHIFT_BND", bnd_c["Ind_ThreeShift"], g_csv["S1_IND_SHIFT_BND"], 2.0),
        ("S1_TOTAL_BND", sum(bnd_c.values()), g_csv["S1_TOTAL_BND"], 2.0),
        ("S2_EDG_EXPORT_MWH", s2_edg, g_csv["S2_EDG_EXPORT_MWH"], 2.0),
        ("S2_NEM_BANK_ADJ_MWH", s2_nem, g_csv["S2_NEM_BANK_ADJ_MWH"], 2.0),
        ("S2_DER_SETTLEMENT_USD", s2_usd, g_csv["S2_DER_SETTLEMENT_USD"], 500.0),
        ("S3_TOTAL_69KV_LOSS_MWH", s3_tot, g_csv["S3_TOTAL_69KV_LOSS_MWH"], 25.0),
        ("S3_COOP_INC_LOSS_MWH", s3_inc, g_csv["S3_COOP_INC_LOSS_MWH"], 25.0),
        ("S3_COOP_INC_COST_USD", s3_usd, g_csv["S3_COOP_INC_COST_USD"], 1500.0),
        ("PCA_Tracker_Rate", pca, g_csv["PCA_Tracker_Rate"], 0.02),
        ("DER_Cost_Shift_Ratio", der_shift, g_csv["DER_Cost_Shift_Ratio"], 0.02),
        ("Coop_Wheeling_Loss_Surcharge", surch, g_csv["Coop_Wheeling_Loss_Surcharge"], 0.02),
        ("Agency_Native_UFE_Rate", ufe, g_csv["Agency_Native_UFE_Rate"], 0.02),
    ]
    for name, ind_v, gold_v, tol in pairs:
        assert abs(ind_v - gold_v) <= tol, "Mismatch %s: indep=%.4f golden=%.4f (tol=%s)" % (name, ind_v, gold_v, tol)

    # Confirm filing call matches
    assert -1.00 <= pca < 1.00 and der_shift >= 2.25 and surch >= 2.35 and 1.00 <= ufe < 3.00
    print("VERIFY PASS (independent Z-bus + standalone recomputation matched all 13 metrics: PCA=$%+.2f, DER=%.2f%%, Surch=$%.2f, UFE=%.2f%%)" % (
        pca, der_shift, surch, ufe))


if __name__ == "__main__":
    main()
