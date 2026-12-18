#!/usr/bin/env python3
"""dr_task2 (Architecture 7b) -- Standalone Independent Verifier (zero imports from core.py or build.py).

Reads ONLY dr_task2/target.zip, parses all regulated operational files from scratch,
independently recomputes all 10 graded sub-basin figures (3 complexes + 4 port terminals + 3 brine clusters),
all 3 sector totals, the FY2027 statutory enforcement ranking and action bands, and all three physical /
over-identification proofs, then asserts exact agreement with generator/figures.json.
"""
import csv
import datetime as dt
import io
import json
import math
import os
import re
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")
BASE_2026 = dt.datetime(2026, 1, 1, 0, 0, 0)
STATUTORY_LINES = [45.0, 125.0, 195.0]
CLASS_LABELS = [
    "Routine Monitoring",
    "Mandatory Abatement Plan",
    "Primary Enforcement Order",
    "Emergency Operational Cap",
]


def ols(X, y):
    c, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return c, y - X @ c


def ols_tstat(X, y, col_idx):
    c, r = ols(X, y)
    n, k = X.shape
    inv = np.linalg.pinv(X.T @ X)
    meat = X.T @ (X * (r ** 2)[:, None])
    cov = (n / max(n - k, 1)) * (inv @ meat @ inv)
    se = math.sqrt(max(cov[col_idx, col_idx], 1e-18))
    return float(c[col_idx]), float(se), float(c[col_idx] / se)


def tsls(X_exog, D_endog, Z_excl, y):
    D = D_endog if D_endog.ndim == 2 else D_endog[:, None]
    Z = Z_excl if Z_excl.ndim == 2 else Z_excl[:, None]
    Z_all = np.column_stack([Z, X_exog])
    W_all = np.column_stack([D, X_exog])
    P, _, _, _ = np.linalg.lstsq(Z_all, W_all, rcond=None)
    beta, _, _, _ = np.linalg.lstsq(Z_all @ P, y, rcond=None)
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
        prt[tds[0]] = {"name": tds[1], "prefecture": tds[2], "zone": tds[3]}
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
        assert len(prt_reg) == 4, f"Expected 4 port terminals, got {len(prt_reg)}"

        # --- Step 1: Thermal Stack Plumes (Closed-Duct Front-Door + Feedstock XML IV) ---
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

        s1_out, s1_iv_out = {}, {}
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
            b_iv = tsls(
                np.column_stack([A[md], A[md] * inv_u[md], Xb[md]]),
                np.column_stack([M[md], M[md] * inv_u[md]]),
                np.column_stack([A[md] * Sc[md], A[md] * Sc[md] * inv_u[md]]),
                Y[md],
            )
            s1_iv_out[c] = float(stk_reg[c]["k_dep"] * np.mean((b_iv[0] + b_iv[1] * inv_u[m26]) * dM26))
            _, _, tM_off = ols_tstat(np.column_stack([M[mo], A[mo], Xb[mo]]), Y[mo], 0)
            _, _, tA_off = ols_tstat(np.column_stack([M[mo], A[mo], Xb[mo]]), Y[mo], 1)
            assert abs(tM_off) < 2.5 and tA_off > 12.0
            assert abs(s1_out[c] - s1_iv_out[c]) / s1_out[c] < 0.05
            assert abs(s1_out[c] - figs["step1_complex_burdens"][c]) <= 0.015
        assert abs(sum(s1_out.values()) - sum(s1_iv_out.values())) / sum(s1_out.values()) < 0.025

        # --- Step 2: Commercial Maritime Fleet Two-Tank Chronological Replay (4 Terminals) ---
        wb = openpyxl.load_workbook(io.BytesIO(read_zip("recovery_hub_tank_and_outfall_balances_2026.xlsx")), data_only=True)
        ws_v = wb["Vessel_Tank_Soundings"]
        vessels = {}
        for row in ws_v.iter_rows(min_row=2, values_only=True):
            if not row or not row[0]:
                continue
            vessels[str(row[0])] = {
                "mgo_open": float(row[6]), "mgo_open_s": float(row[7]),
                "mgo_close": float(row[8]), "hf_open": float(row[10]),
                "hf_open_s": float(row[11]), "hf_close": float(row[12]),
                "events": [],
            }

        for r in csv.DictReader(io.StringIO(read_zip("regional_bunker_delivery_notes_2025_2026.csv").decode("utf-8"))):
            if r["bdn_status"] != "COMPLETED":
                continue
            ts = dt.datetime.strptime(r["delivery_timestamp_jst"], "%Y-%m-%d %H:%M:%S")
            if ts.year != 2026:
                continue
            kind = "BDN_MGO" if r["fuel_grade"] == "MGO_DMA" else "BDN_HF"
            vessels[r["vessel_imo"]]["events"].append((ts, kind, float(r["delivered_mass_t"]), float(r["lab_sulfur_wt_pct"]), None, 0.0, 0.0, 0.0, 0.0))

        for r in csv.DictReader(io.StringIO(read_zip("coastal_voyage_transits_2026.tsv").decode("utf-8")), delimiter="\t"):
            if r["leg_status"] != "COMPLETED":
                continue
            ts = dt.datetime.strptime(r["arrival_timestamp_jst"], "%Y-%m-%d %H:%M:%S")
            if ts.year != 2026:
                continue
            vessels[r["vessel_imo"]]["events"].append((ts, "PASSAGE", float(r["eca_transit_fuel_t"]), float(r["open_sea_fuel_t"]), None, 0.0, 0.0, 0.0, 0.0))

        for r in csv.DictReader(io.StringIO(read_zip("port_vessel_berth_calls_2025_2026.csv").decode("utf-8"))):
            if r["call_status"] != "COMPLETED":
                continue
            ts_dep = dt.datetime.strptime(r["departure_timestamp_jst"], "%Y-%m-%d %H:%M:%S")
            ts_arr = dt.datetime.strptime(r["arrival_timestamp_jst"], "%Y-%m-%d %H:%M:%S")
            if ts_arr.year != 2026:
                continue
            vessels[r["vessel_imo"]]["events"].append((
                ts_dep, "BERTH", float(r["aux_fuel_burned_t"]), float(r["declared_sulfur_wt_pct"]),
                r["port_code"], float(r["berth_hours"]), float(r["wind_speed_ms"]),
                float(r["air_temperature_c"]), float(r["harbor_sox_ugm3"]),
            ))

        s2_out = {p: 0.0 for p in prt_reg}
        max_mgo_err, max_hf_err = 0.0, 0.0
        rate_gold, rate_decl, w_arr, t_arr, y_arr = [], [], [], [], []
        for imo, vd in vessels.items():
            vd["events"].sort(key=lambda x: x[0])
            mt, ms = vd["mgo_open"], vd["mgo_open_s"]
            ht, hs = vd["hf_open"], vd["hf_open_s"]
            for ev in vd["events"]:
                _, kind, q1, v2, pcode, hrs, w_ms, t_c, sox = ev
                if kind == "BDN_MGO":
                    if mt + q1 > 0:
                        ms = (mt * ms + q1 * v2) / (mt + q1)
                    mt += q1
                elif kind == "BDN_HF":
                    if ht + q1 > 0:
                        hs = (ht * hs + q1 * v2) / (ht + q1)
                    ht += q1
                elif kind == "PASSAGE":
                    ht = max(ht - v2, 0.0)
                    mu = min(mt, q1)
                    bk = q1 - mu
                    mt = max(mt - mu, 0.0)
                    ht = max(ht - bk, 0.0)
                elif kind == "BERTH":
                    mu = min(mt, q1)
                    bk = q1 - mu
                    mt = max(mt - mu, 0.0)
                    ht = max(ht - bk, 0.0)
                    s_em = mu * (ms / 100.0) + bk * (hs / 100.0)
                    s2_out[pcode] += s_em
                    rate_gold.append((s_em * 1000.0 / hrs) / w_ms)
                    rate_decl.append((q1 * (v2 / 100.0) * 1000.0 / hrs) / w_ms)
                    w_arr.append(w_ms); t_arr.append(t_c); y_arr.append(sox)
            max_mgo_err = max(max_mgo_err, abs(mt - vd["mgo_close"]))
            max_hf_err = max(max_hf_err, abs(ht - vd["hf_close"]))

        assert max_mgo_err < 1e-5 and max_hf_err < 1e-5, (max_mgo_err, max_hf_err)
        X_enc = np.column_stack([rate_gold, rate_decl, np.ones(len(y_arr)), w_arr, t_arr])
        _, _, t_g = ols_tstat(X_enc, np.asarray(y_arr), 0)
        assert t_g > 50.0, f"Harbor SOx encompassing weak: {t_g}"
        for p in sorted(prt_reg):
            assert abs(s2_out[p] - figs["step2_port_burdens"][p]) <= 0.015, (
                f"{p}: verify={s2_out[p]:.4f} vs figures={figs['step2_port_burdens'][p]}"
            )

        # --- Step 3: Off-Site Brine Recovery Network (23-Node Coupled Conservation) ---
        nodes = list(node_reg.keys())
        n_nodes = len(nodes)
        idx = {nm: i for i, nm in enumerate(nodes)}
        W = np.zeros((n_nodes, n_nodes), dtype=float)
        R = np.zeros((n_nodes, n_nodes), dtype=float)

        for r in csv.DictReader(io.StringIO(read_zip("industrial_waste_manifests_2026.tsv").decode("utf-8")), delimiter="\t"):
            if r["manifest_status"] != "COMPLETED":
                continue
            W[idx[r["origin_node"]], idx[r["destination_node"]]] += float(r["slurry_volume_m3"]) * float(r["sulfur_conc_kg_m3"]) / 1000.0

        for line in read_zip("secondary_reagent_supply_ledger_2026.ndjson").decode("utf-8").splitlines():
            rec = json.loads(line)
            if rec.get("delivery_status") == "ACCEPTED":
                R[idx[rec["supplier_hub_code"]], idx[rec["buyer_facility_code"]]] += float(rec["wet_mass_t"]) * float(rec["sulfur_wt_pct"]) / 100.0

        ws = wb["Node_Tank_Balances"]
        s_open, s_close, q_abs, o_bay = np.zeros(n_nodes), np.zeros(n_nodes), np.zeros(n_nodes), np.zeros(n_nodes)
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row or not row[0]:
                continue
            i = idx[str(row[0])]
            s_open[i], s_close[i], q_abs[i], o_bay[i] = float(row[4]), float(row[5]), float(row[6]), float(row[7])

        F = W + R
        raw_v = (s_close - s_open) + q_abs + o_bay + F.sum(axis=1) - F.sum(axis=0)
        hub_idxs = [i for i, nm in enumerate(nodes) if node_reg[nm]["category"] == "Recovery Hub"]
        assert float(np.max(np.abs(raw_v[hub_idxs]))) < 1e-3
        v_rec = np.maximum(0.0, raw_v)
        v_rec[hub_idxs] = 0.0
        T = s_close + q_abs + o_bay + F.sum(axis=1)
        P = F / T[:, None]
        d = o_bay / T
        assert float(np.max(np.abs(np.linalg.eigvals(P)))) < 0.85
        f_bay = np.linalg.solve(np.eye(n_nodes) - P, d)
        assert abs(float(np.dot(v_rec + s_open, f_bay)) - float(o_bay.sum())) < 0.01

        s3_out = {}
        for cl in ("NCS", "CSF", "SMT"):
            c_idxs = [i for i, nm in enumerate(nodes) if node_reg[nm]["cluster"] == cl]
            s3_out[cl] = float(sum(v_rec[i] * f_bay[i] for i in c_idxs))
            assert abs(s3_out[cl] - figs["step3_cluster_burdens"][cl]) <= 0.015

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
        "Port=%.2f (%s) > Brine=%.2f (%s) > Stack=%.2f (%s) | 10/10 sub-figures exact | 3/3 physical & over-ID proofs PASS"
        % (tot_s2, classify(tot_s2), tot_s3, classify(tot_s3), tot_s1, classify(tot_s1))
    )


if __name__ == "__main__":
    verify()
