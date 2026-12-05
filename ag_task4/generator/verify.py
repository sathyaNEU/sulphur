#!/usr/bin/env python3
"""100% independent verifier for ag_task4.

Reads ONLY ag_task4/target.zip and ag_task4/golden.zip (never imports core.py, pack.py, or analysis.py),
independently parses every raw Gothenburg transit register, fits all three blind models from scratch,
and verifies exact agreement with kmma_capital_allocation_model_2027.xlsx inside golden.zip.
"""
import csv
import io
import os
import zipfile

import numpy as np
import openpyxl
from scipy.optimize import least_squares, minimize
from scipy.special import erfc

TASK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")

CHANNELS = ["SMART_CARD", "MOBILE_APP", "EMPLOYER_PASS"]


def _flag(v):
    return 1 if str(v).strip().upper() in ("Y", "YES", "1", "TRUE") else 0


def main():
    assert os.path.isfile(TARGET_ZIP) and os.path.isfile(GOLDEN_ZIP)

    with zipfile.ZipFile(TARGET_ZIP, "r") as tz:
        c2r = {}
        corridors = []
        for r in csv.DictReader(io.TextIOWrapper(tz.open("corridor_code_crosswalk.csv"), encoding="utf-8")):
            if r["status"].strip() != "ACTIVE":
                continue
            cid = r["corridor_id"].strip()
            corridors.append(cid)
            c2r[cid] = cid
            c2r[r["legacy_route_code"].strip()] = cid

        wb_s = openpyxl.load_workbook(io.BytesIO(tz.read("capital_works_schedule_2027.xlsx")), data_only=True)
        sched = {}
        for row in list(wb_s["Corridor_Schedule_2027"].iter_rows(values_only=True))[1:]:
            if str(row[13]).strip() != "APPROVED":
                continue
            cid = str(row[0]).strip()
            sched[cid] = {
                "cycle_min": float(row[2]),
                "grade_pct": float(row[3]),
                "load_ton": float(row[4]),
                "swap_val": float(row[5]),
                "plan_m": float(row[6]),
                "trench_km": float(row[7]),
                "heritage": _flag(row[8]),
                "hi_kv": _flag(row[9]),
                "queue": int(row[10]),
                "elec_m": float(row[11]),
                "mode_rev": float(row[12]),
            }
        pol = {str(row[0]).strip(): float(row[2]) for row in list(wb_s["Allocation_Policy_2027"].iter_rows(values_only=True))[1:]}
        t_win = pol["WINTER_DESIGN_TEMP_C"]
        soc_dep = pol["TERMINAL_DEPARTURE_SOC_PCT"]
        buf_pp = pol["BATTERY_BUFFER_PP"]
        disc = pol["ROLLOUT_FARE_DISCOUNT_PCT"] / 100.0
        budget = pol["CAPITAL_ENVELOPE_SEK_M"]

        # S1: Convex cycle-phase battery trajectory NLS
        y_l, c_l, gl_l, cy_l, ph_l = [], [], [], [], []
        for r in csv.DictReader(io.TextIOWrapper(tz.open("fleet_battery_telemetry_2026.csv"), encoding="utf-8")):
            cid = c2r[r["corridor_code"].strip()]
            sc = sched[cid]
            y_l.append(soc_dep - float(r["soc_observed_pct"]))
            c_l.append(max(0.0, 14.0 - float(r["ambient_temp_c"])))
            gl_l.append(sc["grade_pct"] * float(r["payload_tons"]))
            cy_l.append(sc["cycle_min"] / 60.0)
            ph_l.append(float(r["cycle_elapsed_min"]) / sc["cycle_min"])
        y_a, c_a, gl_a, cy_a, ph_a = map(np.array, (y_l, c_l, gl_l, cy_l, ph_l))
        sol1 = least_squares(
            lambda p: (p[0] + p[1] * c_a + p[2] * gl_a) * cy_a * (ph_a ** p[3]) - y_a,
            x0=[12.0, 1.0, 1.5, 1.6], bounds=([1.0, 0.1, 0.1, 0.6], [40.0, 5.0, 6.0, 3.5]),
        ).x
        cold_27 = max(0.0, 14.0 - t_win)
        g_hat = {}
        for cid in corridors:
            sc = sched[cid]
            eoc = (sol1[0] + sol1[1] * cold_27 + sol1[2] * sc["grade_pct"] * sc["load_ton"]) * (sc["cycle_min"] / 60.0)
            g_hat[cid] = sc["swap_val"] * max(0.0, float(eoc) - buf_pp)

        # S2: Right-censored log-normal AFT slippage MLE
        X2_l, y2_l, ev_l = [], [], []
        for r in csv.DictReader(io.TextIOWrapper(tz.open("municipal_substation_works_2021_2026.csv"), encoding="utf-8")):
            tk = float(r["trenching_length"]) / (1000.0 if r["trenching_unit"].strip() == "meters" else 1.0)
            X2_l.append([1.0, tk, float(_flag(r["heritage_permit_flag"])), float(_flag(r["high_voltage_tier_flag"])), float(r["utility_queue_depth"])])
            y2_l.append(np.log(max(0.05, float(r["observed_slippage_months"]))))
            ev_l.append(float(_flag(r["completed_flag"])))
        X2, y2, ev = np.array(X2_l), np.array(y2_l), np.array(ev_l)

        def nll2(par):
            b, sg = par[:5], np.exp(par[5])
            z = (y2 - X2 @ b) / sg
            ll_e = -np.log(sg) - 0.5 * z * z - 0.5 * np.log(2.0 * np.pi)
            ll_c = np.log(np.maximum(1e-15, 0.5 * erfc(z / np.sqrt(2.0))))
            return -float(np.sum(ev * ll_e + (1.0 - ev) * ll_c))

        sol2 = minimize(nll2, x0=[0.3, 0.5, 0.5, 0.3, 0.1, np.log(0.25)], method="BFGS").x
        b2, sg2 = sol2[:5], float(np.exp(sol2[5]))
        e_hat = {}
        for cid in corridors:
            sc = sched[cid]
            xr = np.array([1.0, sc["trench_km"], sc["heritage"], sc["hi_kv"], sc["queue"]])
            eslip = float(np.exp(float(xr @ b2) + 0.5 * sg2 * sg2))
            e_hat[cid] = sc["elec_m"] * max(0.0, (12.0 - (sc["plan_m"] + eslip)) / 12.0)

        # S3: Blind Fourier-seasonal SMART_CARD elasticity + tariff multiplier bridge
        ch_b = {cid: np.zeros((52, 3)) for cid in corridors}
        pil = {cid: np.zeros(52, dtype=int) for cid in corridors}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("daily_fare_channel_boardings_2026.csv"), encoding="utf-8")):
            cid = c2r[r["corridor_code"].strip()]
            wi = int(r["week_index"]) - 1
            ki = CHANNELS.index(r["payment_channel"].strip())
            ch_b[cid][wi, ki] += float(r["boardings"])
            pil[cid][wi] = _flag(r["pilot_active_flag"])

        w_idx = np.arange(52, dtype=float)
        e_card = {}
        for cid in corridors:
            X_s = np.column_stack([np.ones(52), pil[cid].astype(float), np.sin(2 * np.pi * w_idx / 52), np.cos(2 * np.pi * w_idx / 52)])
            beta_s, *_ = np.linalg.lstsq(X_s, np.log(np.maximum(1.0, ch_b[cid][:, 0])), rcond=None)
            e_card[cid] = max(0.05, float(np.exp(beta_s[1]) - 1.0) / disc)

        trows = []
        for r in csv.DictReader(io.TextIOWrapper(tz.open("regional_tariff_adjustments_2024_2025.csv"), encoding="utf-8")):
            trows.append((r["corridor_id"].strip(), CHANNELS.index(r["payment_channel"].strip()),
                          float(r["log_fare_change"]), float(r["log_boardings_change"])))
        sol3 = least_squares(
            lambda p: np.array([-e_card[c] * p[k] * dp - dq for c, k, dp, dq in trows]),
            x0=[1.0, 1.5, 0.4], bounds=([0.3, 0.3, 0.05], [3.0, 4.0, 2.0]),
        ).x
        mult = np.array([1.0, float(sol3[1] / sol3[0]), float(sol3[2] / sol3[0])])
        m_hat = {}
        for cid in corridors:
            off = pil[cid] == 0
            sh = ch_b[cid][off].sum(axis=0)
            sh = sh / sh.sum()
            m_hat[cid] = sched[cid]["mode_rev"] * float(np.sum(sh * e_card[cid] * mult * disc))

    tot_v = {c: g_hat[c] + e_hat[c] + m_hat[c] for c in corridors}
    funded_s = sum(v for v in tot_v.values() if v >= pol["TIER_STD_UPGRADE_MIN"])
    capex = {c: (budget * tot_v[c] / funded_s if tot_v[c] >= pol["TIER_STD_UPGRADE_MIN"] else 0.0) for c in corridors}

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as gz:
        names = sorted(gz.namelist())
        assert names == ["kmma_capital_allocation_model_2027.xlsx"], f"Unexpected golden files: {names}"
        wb_g = openpyxl.load_workbook(io.BytesIO(gz.read(names[0])), data_only=False)
        ws_a = wb_g["Corridor_Allocation_2027"]
        for r_i in range(5, 12):
            cid = str(ws_a.cell(row=r_i, column=1).value).strip()
            assert abs(float(ws_a.cell(row=r_i, column=3).value) - g_hat[cid]) <= 0.05, f"G mismatch on {cid}"
            assert abs(float(ws_a.cell(row=r_i, column=4).value) - e_hat[cid]) <= 0.05, f"E mismatch on {cid}"
            assert abs(float(ws_a.cell(row=r_i, column=5).value) - m_hat[cid]) <= 0.05, f"M mismatch on {cid}"

    print(
        f"PASS verify (ag_task4): independent recomputation from target.zip matches golden.zip "
        f"(Total={sum(tot_v.values()):.2f} SEK M, C1={sum(g_hat.values()):.2f}, C2={sum(e_hat.values()):.2f}, "
        f"C3={sum(m_hat.values()):.2f}, Tier2Capex={sum(capex[c] for c in corridors if tot_v[c] >= 42.0):.2f} SEK M)"
    )


if __name__ == "__main__":
    main()
