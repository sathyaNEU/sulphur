#!/usr/bin/env python3
"""dr_task2 (Architecture 7) -- Standalone Independent Verifier (zero imports from core.py or build.py).

Reads ONLY dr_task2/target.zip, parses all regulated operational files from scratch,
independently recomputes all 9 graded sub-basin figures, all 3 sector totals,
the FY2027 statutory enforcement ranking and action bands, and all three non-tautological
over-identification proofs, then asserts exact agreement with generator/figures.json.
"""
import csv
import datetime as dt
import io
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")
BASE_DATE = dt.date(2021, 1, 1)
STATUTORY_LINES = [45.0, 125.0, 195.0]
CLASS_LABELS = [
    "Routine Monitoring",
    "Mandatory Abatement Plan",
    "Primary Enforcement Order",
    "Emergency Operational Cap",
]


def ols(X, y, w=None):
    if w is not None:
        sw = np.sqrt(np.asarray(w, dtype=float))
        c, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    else:
        c, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return c, y - X @ c


def ols_tstat(X, y, col_idx, w=None):
    c, r = ols(X, y, w=w)
    n, k = X.shape
    if w is not None:
        wt = np.asarray(w, dtype=float)
        xtx = X.T @ (X * wt[:, None])
        meat = X.T @ (X * ((wt * r) ** 2)[:, None])
    else:
        xtx = X.T @ X
        meat = X.T @ (X * (r ** 2)[:, None])
    inv = np.linalg.pinv(xtx)
    cov = (n / max(n - k, 1)) * (inv @ meat @ inv)
    se = math.sqrt(max(cov[col_idx, col_idx], 1e-18))
    return float(c[col_idx]), float(se), float(c[col_idx] / se)


def tsls(X_exog, D_endog, Z_excl, y, w=None):
    D = D_endog if D_endog.ndim == 2 else D_endog[:, None]
    Z = Z_excl if Z_excl.ndim == 2 else Z_excl[:, None]
    Z_all = np.column_stack([Z, X_exog])
    W_all = np.column_stack([D, X_exog])
    if w is not None:
        sw = np.sqrt(np.asarray(w, dtype=float))
        Zw, Ww, yw = Z_all * sw[:, None], W_all * sw[:, None], y * sw
    else:
        Zw, Ww, yw = Z_all, W_all, y
    P, _, _, _ = np.linalg.lstsq(Zw, Ww, rcond=None)
    beta, _, _, _ = np.linalg.lstsq(Zw @ P, yw, rcond=None)
    return beta


def parse_registry(html_bytes):
    txt = html_bytes.decode("utf-8")
    tbls = re.findall(r"<tbody>(.*?)</tbody>", txt, re.S)
    assert len(tbls) == 5, f"Expected 5 tables in registry HTML, got {len(tbls)}"
    stk, prt, nodes = {}, {}, {}
    for tr in re.findall(r"<tr>(.*?)</tr>", tbls[0], re.S):
        tds = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        stk[tds[0]] = {
            "name": tds[1], "bearing": float(tds[6]), "k_dep": float(tds[7]),
            "clock_zone": tds[8], "cems_unit": tds[9],
        }
    for tr in re.findall(r"<tr>(.*?)</tr>", tbls[1], re.S):
        tds = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        prt[tds[0]] = {"name": tds[1], "k_port": float(tds[5])}
    for tr in re.findall(r"<tr>(.*?)</tr>", tbls[2], re.S):
        tds = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        nodes[tds[0]] = {"name": tds[1], "category": tds[2], "cluster": tds[3]}
    return stk, prt, nodes


def classify(v):
    return CLASS_LABELS[sum(1 for ln in STATUTORY_LINES if v >= ln)]


def verify():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(FIGURES_JSON), f"Missing {FIGURES_JSON}"
    figs = json.load(open(FIGURES_JSON, encoding="utf-8"))

    with zipfile.ZipFile(TARGET_ZIP) as zf:
        def read_zip(fname):
            for nm in zf.namelist():
                if nm == fname or nm.endswith("/" + fname):
                    return zf.read(nm)
            raise KeyError(fname)

        stk_reg, prt_reg, node_reg = parse_registry(read_zip("basin_facility_and_monitor_registry.html"))

        # --- Step 1: Thermal Stack Plumes (Front-Door + Feedstock XML IV) ---
        xml_root = ET.fromstring(read_zip("feedstock_fuel_sulfur_assays_2022_2026.xml"))
        lots = {}
        for ce in xml_root.findall("complex"):
            cc = ce.attrib["complex_code"]
            for le in ce.findall("assay_lot"):
                lots[(cc, le.attrib["lot_code"])] = float(le.find("sulfur_wt_pct").text)

        s1_by_c = {c: [] for c in stk_reg}
        reader1 = csv.DictReader(io.StringIO(read_zip("airshed_stack_and_corridor_hourly_2022_2026.csv").decode("utf-8")))
        for r in reader1:
            if r["qa_status"] != "VALID":
                continue
            c = r["complex_code"]
            ts = dt.datetime.strptime(r["block_timestamp_local"], "%Y-%m-%d %H:%M:%S")
            if stk_reg[c]["clock_zone"] == "UTC":
                ts = ts + dt.timedelta(hours=9)
            A = float(r["furnace_throughput_t"])
            raw_m = float(r["cems_stack_value"])
            flow = float(r["stack_gas_flow_nm3"])
            M = (raw_m * flow / 1e6) if r["cems_unit"] == "mg/Nm3" else raw_m
            u = float(r["wind_speed_ms"])
            wd = float(r["wind_dir_deg"])
            Y = float(r["corridor_sox_ugm3"])
            t_c = float(r["air_temperature_c"])
            baro = float(r["baro_hpa"])
            rain = float(r["precip_mm"])
            sg = lots[(c, r["feedstock_lot_code"])]
            ang = abs(((wd - stk_reg[c]["bearing"] + 180.0) % 360.0) - 180.0)
            dw = 1 if ang <= 55.0 else 0
            s1_by_c[c].append((ts.year == 2026, A, M, u, dw, Y, t_c, baro, rain, sg))

        s1_out = {}
        s1_iv_out = {}
        for c, rows in sorted(s1_by_c.items()):
            is_26 = np.array([x[0] for x in rows], dtype=bool)
            A = np.array([x[1] for x in rows], dtype=float)
            M = np.array([x[2] for x in rows], dtype=float)
            u = np.array([x[3] for x in rows], dtype=float)
            dw = np.array([x[4] for x in rows], dtype=int)
            Y = np.array([x[5] for x in rows], dtype=float)
            tc = np.array([x[6] for x in rows], dtype=float)
            baro = np.array([x[7] for x in rows], dtype=float)
            rain = np.array([x[8] for x in rows], dtype=float)
            sg = np.array([x[9] for x in rows], dtype=float)
            inv_u = 1.0 / u
            sh = (A == 0.0).astype(int)
            ma = sh == 0
            md = ma & (dw == 1)
            mo = ma & (dw == 0)
            m26 = is_26 & (dw == 1)
            Xb = np.column_stack([np.ones_like(u), tc, baro, rain, inv_u])
            Sc = sg - np.mean(sg[ma])
            c1, _ = ols(np.column_stack([A[ma], A[ma] * Sc[ma], Xb[ma]]), M[ma])
            dM26 = np.where(sh[m26] == 1, 0.0, c1[0] * A[m26] + c1[1] * A[m26] * Sc[m26])
            c2, _ = ols(np.column_stack([M[md], M[md] * inv_u[md], A[md], A[md] * inv_u[md], Xb[md]]), Y[md])
            s1_out[c] = float(stk_reg[c]["k_dep"] * np.mean((c2[0] + c2[1] * inv_u[m26]) * dM26))
            # Exogenous feedstock sulfur-grade IV cross-check
            b_iv = tsls(
                np.column_stack([A[md], A[md] * inv_u[md], Xb[md]]),
                np.column_stack([M[md], M[md] * inv_u[md]]),
                np.column_stack([A[md] * Sc[md], A[md] * Sc[md] * inv_u[md]]),
                Y[md],
            )
            s1_iv_out[c] = float(stk_reg[c]["k_dep"] * np.mean((b_iv[0] + b_iv[1] * inv_u[m26]) * dM26))
            # Over-ID off-plume check
            _, _, tM_off = ols_tstat(np.column_stack([M[mo], A[mo], Xb[mo]]), Y[mo], 0)
            _, _, tA_off = ols_tstat(np.column_stack([M[mo], A[mo], Xb[mo]]), Y[mo], 1)
            assert abs(tM_off) < 2.2, f"{c} off-plume t(M)={tM_off:.2f}"
            assert tA_off > 12.0, f"{c} off-plume t(A)={tA_off:.2f}"
            assert abs(s1_out[c] - s1_iv_out[c]) / s1_out[c] < 0.05, f"{c} IV mismatch"
            assert abs(s1_out[c] - figs["step1_complex_burdens"][c]) <= 0.015, (
                f"{c}: verify={s1_out[c]:.4f} vs figures={figs['step1_complex_burdens'][c]}"
            )
        assert abs(sum(s1_out.values()) - sum(s1_iv_out.values())) / sum(s1_out.values()) < 0.025

        # --- Step 2: Commercial Maritime Port Auxiliary Boilers (Fuzzy RKD at v0 = 80.0) ---
        s2_by_p = {p: [] for p in prt_reg}
        reader2 = csv.DictReader(io.StringIO(read_zip("port_vessel_berth_emissions_2021_2026.csv").decode("utf-8")))
        for r in reader2:
            if r["call_status"] != "COMPLETED":
                continue
            p = r["port_code"]
            ts = dt.datetime.strptime(r["arrival_timestamp_jst"], "%Y-%m-%d %H:%M:%S")
            d_i = (ts.date() - BASE_DATE).days
            s2_by_p[p].append((
                d_i, 1 if ts.year >= 2023 else 0, 1 if ts.year == 2026 else 0,
                float(r["berth_thermal_index"]), float(r["aux_boiler_mwh"]), float(r["harbor_sox_ugm3"]),
                float(r["wind_speed_ms"]), float(r["air_temperature_c"]), float(r["tidal_range_m"]),
            ))

        s2_out = {}
        for p, rows in sorted(s2_by_p.items()):
            days = np.array([x[0] for x in rows], dtype=int)
            post = np.array([x[1] for x in rows], dtype=int)
            is_26 = np.array([x[2] for x in rows], dtype=int)
            V = np.array([x[3] for x in rows], dtype=float)
            A = np.array([x[4] for x in rows], dtype=float)
            Y = np.array([x[5] for x in rows], dtype=float)
            wind = np.array([x[6] for x in rows], dtype=float)
            temp = np.array([x[7] for x in rows], dtype=float)
            tide = np.array([x[8] for x in rows], dtype=float)
            doy = days % 365.25
            Xcov = np.column_stack([temp, wind, tide, np.sin(2.0 * np.pi * doy / 365.25), np.cos(2.0 * np.pi * doy / 365.25)])
            dv = V - 80.0
            dvp = np.maximum(dv, 0.0)
            w = np.maximum(0.0, 1.0 - np.abs(dv) / 46.0)
            # Pre-2023 zero-kink placebo check (consistent h = 46 local quadratic)
            m_pre = (post == 0) & (w > 0)
            _, _, tA_pre = ols_tstat(np.column_stack([dvp[m_pre], np.ones(np.sum(m_pre)), dv[m_pre], dv[m_pre] ** 2, Xcov[m_pre]]), A[m_pre], 0, w=w[m_pre])
            _, _, tY_pre = ols_tstat(np.column_stack([dvp[m_pre], np.ones(np.sum(m_pre)), dv[m_pre], dv[m_pre] ** 2, Xcov[m_pre]]), Y[m_pre], 0, w=w[m_pre])
            assert abs(tA_pre) < 2.2 and abs(tY_pre) < 2.2, f"{p} pre-2023 placebo failed: {tA_pre:.2f}, {tY_pre:.2f}"
            # Post-2023 local quadratic RKD (h = 46, triangular kernel)
            m = (post == 1) & (w > 0)
            Xex = np.column_stack([np.ones(np.sum(m)), dv[m], dv[m] ** 2, Xcov[m]])
            beta_hat = float(tsls(Xex, A[m], dvp[m], Y[m], w=w[m])[0])
            s2_out[p] = float(beta_hat * np.sum(A[is_26 == 1]) * prt_reg[p]["k_port"])
            assert abs(s2_out[p] - figs["step2_port_burdens"][p]) <= 0.015, (
                f"{p}: verify={s2_out[p]:.4f} vs figures={figs['step2_port_burdens'][p]}"
            )

        # --- Step 3: Off-Site Brine Recovery Network (23-Node Coupled Conservation) ---
        nodes = list(node_reg.keys())
        n_nodes = len(nodes)
        idx = {nm: i for i, nm in enumerate(nodes)}
        W = np.zeros((n_nodes, n_nodes), dtype=float)
        R = np.zeros((n_nodes, n_nodes), dtype=float)

        reader_w = csv.DictReader(io.StringIO(read_zip("industrial_waste_manifests_2026.tsv").decode("utf-8")), delimiter="\t")
        for r in reader_w:
            if r["manifest_status"] != "COMPLETED":
                continue
            W[idx[r["origin_node"]], idx[r["destination_node"]]] += float(r["slurry_volume_m3"]) * float(r["sulfur_conc_kg_m3"]) / 1000.0

        for line in read_zip("secondary_reagent_supply_ledger_2026.ndjson").decode("utf-8").splitlines():
            rec = json.loads(line)
            if rec.get("delivery_status") == "ACCEPTED":
                R[idx[rec["supplier_hub_code"]], idx[rec["buyer_facility_code"]]] += float(rec["wet_mass_t"]) * float(rec["sulfur_wt_pct"]) / 100.0

        wb = openpyxl.load_workbook(io.BytesIO(read_zip("recovery_hub_tank_and_outfall_balances_2026.xlsx")), data_only=True)
        ws = wb["Node_Tank_Balances"]
        S_open, S_close, q_abs, o_bay = np.zeros(n_nodes), np.zeros(n_nodes), np.zeros(n_nodes), np.zeros(n_nodes)
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row or not row[0]:
                continue
            i = idx[str(row[0])]
            S_open[i], S_close[i], q_abs[i], o_bay[i] = float(row[4]), float(row[5]), float(row[6]), float(row[7])

        F = W + R
        raw_v = (S_close - S_open) + q_abs + o_bay + F.sum(axis=1) - F.sum(axis=0)
        hub_idxs = [i for i, nm in enumerate(nodes) if node_reg[nm]["category"] == "Recovery Hub"]
        assert float(np.max(np.abs(raw_v[hub_idxs]))) < 1e-3, f"Hub balance residual too large: {np.max(np.abs(raw_v[hub_idxs]))}"
        v_rec = np.maximum(0.0, raw_v)
        v_rec[hub_idxs] = 0.0
        T = S_close + q_abs + o_bay + F.sum(axis=1)
        P = F / T[:, None]
        d = o_bay / T
        eig_max = float(np.max(np.abs(np.linalg.eigvals(P))))
        assert eig_max < 0.85, f"Spectral radius {eig_max}"
        f_bay = np.linalg.solve(np.eye(n_nodes) - P, d)
        # Global bay outfall conservation check
        tot_attr = float(np.dot(v_rec + S_open, f_bay))
        tot_obs = float(o_bay.sum())
        assert abs(tot_attr - tot_obs) < 0.01, f"Bay outfall conservation error: {abs(tot_attr - tot_obs)}"

        s3_out = {}
        for cl in ("NCS", "CSF", "SMT"):
            c_idxs = [i for i, nm in enumerate(nodes) if node_reg[nm]["cluster"] == cl]
            s3_out[cl] = float(sum(v_rec[i] * f_bay[i] for i in c_idxs))
            assert abs(s3_out[cl] - figs["step3_cluster_burdens"][cl]) <= 0.015, (
                f"{cl}: verify={s3_out[cl]:.4f} vs figures={figs['step3_cluster_burdens'][cl]}"
            )

    tot_s1, tot_s2, tot_s3 = sum(s1_out.values()), sum(s2_out.values()), sum(s3_out.values())
    assert abs(tot_s1 - figs["step1_sector_total"]) <= 0.02
    assert abs(tot_s2 - figs["step2_sector_total"]) <= 0.02
    assert abs(tot_s3 - figs["step3_sector_total"]) <= 0.02

    ranking = sorted([("stack_plumes", tot_s1), ("port_aux", tot_s2), ("brine_recovery", tot_s3)], key=lambda kv: -kv[1])
    assert [k for k, _ in ranking] == ["port_aux", "brine_recovery", "stack_plumes"], ranking
    assert classify(tot_s2) == "Primary Enforcement Order"
    assert classify(tot_s3) == "Mandatory Abatement Plan"
    assert classify(tot_s1) == "Mandatory Abatement Plan"

    print(
        "VERIFY PASS dr_task2 (standalone from target.zip): "
        "Port=%.2f (%s) > Brine=%.2f (%s) > Stack=%.2f (%s) | 9/9 sub-figures exact | 3/3 over-ID proofs PASS"
        % (tot_s2, classify(tot_s2), tot_s3, classify(tot_s3), tot_s1, classify(tot_s1))
    )


if __name__ == "__main__":
    verify()
