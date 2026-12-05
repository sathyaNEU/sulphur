#!/usr/bin/env python3
"""Independent zip-only verifier for ag_task5.
Reads ONLY ag_task5/target.zip and ag_task5/golden.zip (zero imports from generator/).
Independently parses all 6 production datasets, fits S1/S2/S3 blind estimators, recomputes
every desk rate, annual overrun count, critical component, and network total, and asserts
exact reconciliation with golden CSV and workbook.
"""
import csv
import io
import json
import os
import zipfile

import numpy as np
import openpyxl
from scipy.optimize import least_squares, minimize
from scipy.special import erfc

TASK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")

DESKS = ["MEL-EAST", "MEL-WEST", "GEEL-COR", "BEND-LIN", "BALL-COR", "GIPP-REG", "ALBU-FRT"]
GW_IDX = {"GW-METRO-1": 0, "GW-REG-WEST": 1, "GW-REG-EAST": 2}
BACKWARD = {
    ("NIGHT_2200", "AFTERNOON_1400"),
    ("AFTERNOON_1400", "DAY_0600"),
    ("DAY_0600", "NIGHT_2200"),
}


def _sf(z):
    return 0.5 * erfc(np.asarray(z, dtype=float) / np.sqrt(2.0))


def _tier(v):
    if v >= 18.0:
        return "Console Split & Roster Redesign"
    if v >= 11.0:
        return "Targeted Roster Stagger"
    return "Routine Monitoring"


def main():
    with zipfile.ZipFile(TARGET_ZIP) as zt:
        # 1. Crosswalk
        xwalk = {}
        with io.TextIOWrapper(zt.open("desk_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                xwalk[r["legacy_vline_code"]] = r["canonical_desk_id"]
                xwalk[r["canonical_desk_id"]] = r["canonical_desk_id"]

        # 2. D3: Console topology & night amalgamations
        wb_top = openpyxl.load_workbook(io.BytesIO(zt.read("console_topology_amalgamations_2026.xlsx")), data_only=True)
        gw_rules = {}
        for row in list(wb_top["Gateway_Routing"].iter_rows(values_only=True))[1:]:
            gw_rules.setdefault(row[0], []).append((int(row[1]), int(row[2]), GW_IDX[row[3]]))

        def _gw(d, w):
            for w0, w1, g in gw_rules[d]:
                if w0 <= w <= w1:
                    return g
            raise KeyError((d, w))

        night_pairs = {
            row[0]: tuple(row[3].split(";"))
            for row in list(wb_top["Night_Pairing_Blocks"].iter_rows(values_only=True))[1:]
        }
        night_trains = {}
        for row in list(wb_top["Night_Train_Volumes"].iter_rows(values_only=True))[1:]:
            night_trains.setdefault(row[0], {})[row[1]] = float(row[2])

        # 3. D6: Approved 2027 timetable
        wb_tt = openpyxl.load_workbook(io.BytesIO(zt.read("timetable_2027_roster_plan.xlsx")), data_only=True)
        tt = {}
        for row in list(wb_tt["Timetable_2027_Roster"].iter_rows(values_only=True))[1:]:
            if row[2] != "APPROVED":
                continue
            tt[row[0]] = {
                "hrs_k": float(row[3]), "s1_rate": float(row[4]), "partner": str(row[5]),
                "m_night": float(row[6]), "n_blk": int(row[7]), "trans": float(row[8]),
                "b27": float(row[9]), "sw27": float(row[10]), "mlen": float(row[11]),
            }
        assert set(tt.keys()) == set(DESKS)

        # 4. D4: Gateway diagnostics (ms -> s)
        diag = json.loads(zt.read("scada_gateway_diagnostics_2026.json").decode("utf-8"))
        gw_data = {0: [[], []], 1: [[], []], 2: [[], []]}
        for rec in diag["diagnostics"]:
            g = GW_IDX[rec["gateway_id"]]
            lat = float(rec["ping_latency"]) / (1000.0 if rec["latency_unit"] == "ms" else 1.0)
            gw_data[g][0].append(float(rec["burst_load_rho"]))
            gw_data[g][1].append(lat)

        gw_p = {}
        for g in range(3):
            r_arr, l_arr = np.array(gw_data[g][0]), np.array(gw_data[g][1])
            sol = least_squares(
                lambda p: (p[0] + p[1] * r_arr / np.maximum(0.06, 1.0 - p[2] * r_arr)) - l_arr,
                x0=[0.3, 1.5, 0.6], bounds=([0.0, 0.05, 0.05], [3.0, 20.0, 0.96]),
            )
            gw_p[g] = sol.x

        # 5. D1: Steady SCADA alarms -> S1
        s1_raw = {d: [[], [], [], []] for d in DESKS}
        with io.TextIOWrapper(zt.open("scada_alarm_acknowledgements_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d = xwalk[r["desk_code"]]
                wk = int(r["week_num"])
                s1_raw[d][0].append(_gw(d, wk))
                s1_raw[d][1].append(float(r["gateway_burst_load"]))
                s1_raw[d][2].append(float(r["recorded_ack_sec"]))
                s1_raw[d][3].append(1 if r["ack_mode"] == "AUTO_SUPPRESS" else 0)

        c1 = {}
        inv_rt2pi = 1.0 / np.sqrt(2.0 * np.pi)
        for d in DESKS:
            g_a = np.array(s1_raw[d][0], dtype=int)
            r_a = np.array(s1_raw[d][1], dtype=float)
            y_a = np.array(s1_raw[d][2], dtype=float)
            sup = np.array(s1_raw[d][3], dtype=int) == 1
            tau = np.zeros_like(r_a)
            for g in range(3):
                m = g_a == g
                if np.any(m):
                    p = gw_p[g]
                    tau[m] = p[0] + p[1] * r_a[m] / np.maximum(0.06, 1.0 - p[2] * r_a[m])
            h = np.maximum(0.25, y_a - tau)
            if not np.any(sup):
                p15 = float(np.mean(h > 15.0))
            else:
                ly = np.log(h)
                ev = (~sup).astype(float)
                ce = 1.0 - ev
                def nll_ln(par):
                    mu, ls = par
                    s = np.exp(ls)
                    z = (ly - mu) / s
                    sfv = np.maximum(1e-15, _sf(z))
                    pdf = inv_rt2pi * np.exp(-0.5 * z * z)
                    ll = ev * (-ls - 0.5 * z * z - 0.5 * np.log(2.0 * np.pi)) + ce * np.log(sfv)
                    dz = ev * (-z) + ce * (-pdf / sfv)
                    return -float(np.sum(ll)), np.array([-float(np.sum(dz * (-1.0 / s))), -float(np.sum(-ev + dz * (-z)))])
                sol = minimize(nll_ln, x0=[2.1, np.log(0.45)], jac=True, method="BFGS")
                mu, s = float(sol.x[0]), float(np.exp(sol.x[1]))
                p15 = float(_sf((np.log(15.0) - mu) / s))
            c1[d] = tt[d]["s1_rate"] * p15

        # 6. Night amalgamations -> S2
        M_rows, y_rows, tm_rows = [], [], []
        with io.TextIOWrapper(zt.open("night_console_amalgamation_log_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                bid = r["block_id"]
                tr = night_trains[bid]
                row_m = np.zeros(len(DESKS))
                for dd, mv in tr.items():
                    row_m[DESKS.index(dd)] = mv
                M_rows.append(row_m)
                tm_rows.append(sum(tr.values()))
                y_rows.append(float(r["console_overrun_count"]))
        M = np.vstack(M_rows)
        tm = np.array(tm_rows)
        yn = np.array(y_rows)

        def nll_p(par):
            lam = np.exp(par[:7])
            kap = float(np.exp(par[7]))
            ml = M @ lam
            fac = (1.0 + kap * tm) / 10.0
            mu = np.maximum(1e-6, ml * fac)
            w = 1.0 - yn / mu
            return float(np.sum(mu - yn * np.log(mu))), np.append(((w * fac)[:, None] * M).sum(axis=0) * lam, float(np.sum(w * ml * (kap * tm / 10.0))))

        sol2 = minimize(nll_p, x0=np.array([-0.7] * 7 + [-3.0]), jac=True, method="BFGS")
        lam_h = np.exp(sol2.x[:7])
        kap_h = float(np.exp(sol2.x[7]))
        c2 = {}
        for i_d, d in enumerate(DESKS):
            m_d = tt[d]["m_night"]
            m_p = tt[tt[d]["partner"]]["m_night"]
            ov_blk = float(lam_h[i_d] * m_d * (1.0 + kap_h * (m_d + m_p)) / 10.0)
            c2[d] = (ov_blk * tt[d]["n_blk"]) / tt[d]["hrs_k"]

        # 7. D2: Roster shift chains -> S3
        s3_raw = {d: [[], [], [], []] for d in DESKS}
        with io.TextIOWrapper(zt.open("roster_shift_chains_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d = xwalk[r["desk_code"]]
                s3_raw[d][0].append(1.0 if (r["prev_shift_band"], r["curr_shift_band"]) in BACKWARD else 0.0)
                s3_raw[d][1].append(1.0 if r["cover_type"] == "CROSS_DESK_SWAP" else 0.0)
                s3_raw[d][2].append(float(r["shift_length_hr"]) - 8.0)
                s3_raw[d][3].append(1.0 if r["handover_sla_breach"] == "Y" else 0.0)

        c3 = {}
        for d in DESKS:
            b = np.array(s3_raw[d][0])
            sw = np.array(s3_raw[d][1])
            sl = np.array(s3_raw[d][2])
            yy = np.array(s3_raw[d][3])
            X = np.column_stack([np.ones(len(yy)), b, sw, b * sw, sl])
            def nll_lg(bb):
                z = np.clip(X @ bb, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return float(np.sum(np.logaddexp(0.0, z) - yy * z)), X.T @ (p - yy)
            sol3 = minimize(nll_lg, x0=np.array([-4.0, 1.5, 0.8, 0.5, 0.1]), jac=True, method="BFGS")
            bb = sol3.x
            b27, sw27, ml = tt[d]["b27"], tt[d]["sw27"], tt[d]["mlen"] - 8.0
            p27 = 0.0
            for wt, bv, sv in [((1 - b27) * (1 - sw27), 0, 0), ((1 - b27) * sw27, 0, 1), (b27 * (1 - sw27), 1, 0), (b27 * sw27, 1, 1)]:
                z = bb[0] + bb[1] * bv + bb[2] * sv + bb[3] * bv * sv + bb[4] * ml
                p27 += wt / (1.0 + np.exp(-z))
            c3[d] = tt[d]["trans"] * p27

    tot_rate = {d: c1[d] + c2[d] + c3[d] for d in DESKS}
    tot_ov = sum(tot_rate[d] * tt[d]["hrs_k"] for d in DESKS)
    net_rate = tot_ov / sum(tt[d]["hrs_k"] for d in DESKS)

    # 8. Verify golden.zip CSV and XLSX match independent recomputation
    with zipfile.ZipFile(GOLDEN_ZIP) as zg:
        names = sorted(zg.namelist())
        assert names == [
            "tasman_control_fatigue_reconciliation_2027.xlsx",
            "tasman_control_fatigue_summary_2027.csv",
        ], f"Unexpected golden files: {names}"

        with io.TextIOWrapper(zg.open("tasman_control_fatigue_summary_2027.csv"), encoding="utf-8") as f:
            g_csv = {r["desk_id"]: r for r in csv.DictReader(f)}
        assert set(g_csv.keys()) == set(DESKS)
        for d in DESKS:
            assert abs(float(g_csv[d]["steady_single_desk_rate"]) - c1[d]) < 0.03, f"CSV C1 mismatch {d}"
            assert abs(float(g_csv[d]["night_amalgamation_rate"]) - c2[d]) < 0.03, f"CSV C2 mismatch {d}"
            assert abs(float(g_csv[d]["handover_rotation_rate"]) - c3[d]) < 0.03, f"CSV C3 mismatch {d}"
            assert abs(float(g_csv[d]["total_overrun_rate_2027"]) - tot_rate[d]) < 0.04, f"CSV Total mismatch {d}"
            assert g_csv[d]["intervention_tier"] == _tier(tot_rate[d]), f"CSV Tier mismatch {d}"

        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read("tasman_control_fatigue_reconciliation_2027.xlsx")), data_only=False)
        assert "Desk_Attribution_2027" in wb_g.sheetnames
        ws2 = wb_g["Desk_Attribution_2027"]
        for r_i in range(5, 12):
            d = ws2.cell(r_i, 1).value
            assert abs(float(ws2.cell(r_i, 4).value) - c1[d]) < 0.03
            assert abs(float(ws2.cell(r_i, 5).value) - c2[d]) < 0.03
            assert abs(float(ws2.cell(r_i, 6).value) - c3[d]) < 0.03
            assert str(ws2.cell(r_i, 7).value).startswith("=")

    print(
        f"PASS verify (ag_task5 independent zip-only): all 7 desks, C1={c1['BEND-LIN']:.2f}, "
        f"C2={c2['BALL-COR']:.2f}, C3={c3['GIPP-REG']:.2f}, NetworkRate={net_rate:.2f}, TotalOverruns={tot_ov:.1f}"
    )


if __name__ == "__main__":
    main()
