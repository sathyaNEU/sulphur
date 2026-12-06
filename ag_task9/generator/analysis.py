#!/usr/bin/env python3
"""Independent zip-only analysis engine for ag_task9 (reads ONLY target.zip; zero core.py data imports)."""
import csv
import datetime as dt
import io
import os
import zipfile

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import minimize
from scipy.special import erf, erfc

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")

EXTRACT_DATE = dt.date(2026, 10, 31)
DEADLINE_DATE = dt.date(2027, 11, 1)
TIER_LINES = [25.0, 55.0]
CL_DEEP_FACTOR = 21.5

COMPARTMENTS = [
    "ALBL-NOORD", "KRIM-OOST", "PUTT-MIDD", "BIES-RIV",
    "SCHI-DOCK", "VOOR-WEST", "HOEK-ZUID",
]


def _parse_date(s: str) -> dt.date:
    s = s.strip()
    if len(s) == 10 and s[4] == "-":
        return dt.date.fromisoformat(s)
    d, m, y = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _parse_dt(s: str) -> str:
    s = s.strip()
    dpart, tpart = s.split(" ")
    d = _parse_date(dpart)
    return f"{d.isoformat()} {tpart}"


def _norm_cdf(x):
    return 0.5 * (1.0 + erf(x / np.sqrt(2.0)))


def _norm_sf(x):
    return 0.5 * erfc(x / np.sqrt(2.0))


def _pava_decreasing(y_means, weights):
    blocks = [[float(y_means[i]), float(weights[i]), i, i] for i in range(len(y_means))]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] < blocks[i + 1][0]:
            w_tot = blocks[i][1] + blocks[i + 1][1]
            y_avg = (blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / max(1e-12, w_tot)
            blocks[i] = [y_avg, w_tot, blocks[i][2], blocks[i + 1][3]]
            blocks.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    out = np.zeros(len(y_means), dtype=float)
    for val, _, lo, hi in blocks:
        out[lo : hi + 1] = val
    return out


def load_from_zip(zip_path=TARGET_ZIP):
    """Load and reconcile all six interlinked production datasets directly from target.zip."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        # D6: Asset Register Workbook
        wb = load_workbook(io.BytesIO(zf.read("polder_hydraulic_asset_register.xlsx")), data_only=True)
        ws_cw = wb["Gauge_Code_Crosswalk"]
        st_map, comp_map = {}, {}
        for row in list(ws_cw.iter_rows(values_only=True))[1:]:
            leg_st, can_st, leg_c, can_c, _ = row
            st_map[str(leg_st)] = str(can_st)
            st_map[str(can_st)] = str(can_st)
            comp_map[str(leg_c)] = str(can_c)
            comp_map[str(can_c)] = str(can_c)

        ws_assets = wb["Compartment_Assets"]
        assets_all = list(ws_assets.iter_rows(values_only=True))
        a_hdr = list(assets_all[0])
        assets = {}
        draft_asset_count = 0
        for row in assets_all[1:]:
            rec = dict(zip(a_hdr, row))
            if rec["register_status"] != "ACTIVE":
                draft_asset_count += 1
                continue
            c = str(rec["compartment_code"])
            assets[c] = dict(
                compartment_name=str(rec["compartment_name"]),
                station_code=str(rec["station_code"]),
                crest_nap_cm=float(rec["crest_nap_cm"]),
                design_datum_nap_cm=float(rec["design_datum_nap_cm"]),
                normal_river_datum_nap_cm=float(rec["normal_river_datum_nap_cm"]),
                design_surge_excess_cm=float(rec["design_surge_excess_cm"]),
                area_ha=float(rec["open_water_area_ha"]),
                norm_canal_nap_cm=float(rec["norm_canal_nap_cm"]),
                sluice_lock_nap_cm=float(rec["sluice_lockout_nap_cm"]),
                q_sluice_m3s=float(rec["sluice_rated_m3s"]),
                q_pump_rated_m3s=float(rec["pump_rated_m3s"]),
                h_nom_cm=float(rec["pump_nominal_head_cm"]),
            )

        ws_seg = wb["Perimeter_Dike_Segments"]
        seg_all = list(ws_seg.iter_rows(values_only=True))
        s_hdr = list(seg_all[0])
        segments = {c: [] for c in COMPARTMENTS}
        for row in seg_all[1:]:
            rec = dict(zip(s_hdr, row))
            segments[str(rec["compartment_code"])].append(dict(
                segment_id=str(rec["segment_id"]),
                length_km=float(rec["segment_length_km"]),
                toe_m_nap=float(rec["sheet_pile_toe_m_nap"]),
                clay_m=float(rec["clay_blanket_thickness_m"]),
                bh_id=str(rec["nearest_borehole_id"]),
            ))

        # D1: Estuary River Gauge Hydrographs
        gauge_map = {}
        d1_count = 0
        with io.TextIOWrapper(zf.open("estuary_river_gauge_hydrographs_2022_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d1_count += 1
                st = st_map[row["station_code"]]
                ts = _parse_dt(row["observation_datetime"])
                gauge_map[(st, ts)] = float(row["river_stage_nap_cm"])

        # D2: Borehole Piezometer Stratigraphy
        bh_obs = {c: {"SHALLOW": ([], []), "DEEP": ([], [])} for c in COMPARTMENTS}
        bh_pleist_top = {}
        bh_layers = {c: {} for c in COMPARTMENTS}
        d2_count = 0
        with io.TextIOWrapper(zf.open("borehole_piezometer_stratigraphy_2022_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d2_count += 1
                c = comp_map[row["compartment_code"]]
                st = st_map[row["station_code"]]
                ts = _parse_dt(row["observation_datetime"])
                bid = row["borehole_id"]
                scr = float(row["screen_elevation_m_nap"])
                ptop = float(row["pleistocene_top_m_nap"])
                bh_pleist_top[bid] = ptop
                layer = "DEEP" if scr < ptop else "SHALLOW"
                bh_layers[c][bid] = layer
                de = gauge_map[(st, ts)] - assets[c]["normal_river_datum_nap_cm"]
                dh = float(row["piezo_head_nap_cm"]) - float(row["baseline_head_nap_cm"])
                bh_obs[c][layer][0].append(de)
                bh_obs[c][layer][1].append(dh)

        # Compute length-weighted and count-weighted deep perimeter share per compartment
        for c in COMPARTMENTS:
            tot_km = sum(s["length_km"] for s in segments[c])
            dp_km = sum(s["length_km"] for s in segments[c] if s["toe_m_nap"] > bh_pleist_top[s["bh_id"]])
            dp_cnt = sum(1 for s in segments[c] if s["toe_m_nap"] > bh_pleist_top[s["bh_id"]])
            assets[c]["w_deep_km"] = dp_km / tot_km
            assets[c]["w_deep_cnt"] = dp_cnt / float(len(segments[c]))
            assets[c]["total_perimeter_km"] = tot_km
            assets[c]["n_bh_dp"] = sum(1 for v in bh_layers[c].values() if v == "DEEP")
            assets[c]["n_bh_sh"] = sum(1 for v in bh_layers[c].values() if v == "SHALLOW")

        # D2b: Ditch Salinity & Conductivity TSV
        cl_base = {c: [] for c in COMPARTMENTS}
        cl_hw = {c: ([], []) for c in COMPARTMENTS}
        d2b_count = 0
        with io.TextIOWrapper(zf.open("ditch_salinity_conductivity_2022_2026.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                d2b_count += 1
                c = comp_map[row["compartment_code"]]
                st = st_map[row["station_code"]]
                ts = _parse_dt(row["sample_datetime"])
                cl_v = float(row["chloride_mgl"])
                if row["sampling_regime"] == "BASELINE":
                    cl_base[c].append(cl_v)
                else:
                    de = gauge_map[(st, ts)] - assets[c]["normal_river_datum_nap_cm"]
                    cl_hw[c][0].append(de)
                    cl_hw[c][1].append(cl_v)

        chloride = {}
        for c in COMPARTMENTS:
            b_mean = float(np.mean(cl_base[c]))
            chloride[c] = dict(
                base_mgl=b_mean,
                de=np.array(cl_hw[c][0], dtype=float),
                cl_spike=np.array(cl_hw[c][1], dtype=float) - b_mean,
            )

        # D3: Hourly Sluice & Pump SCADA
        scada_active = {c: ([], []) for c in COMPARTMENTS}
        storm_eps_raw = {c: {} for c in COMPARTMENTS}
        d3_count = 0
        with io.TextIOWrapper(zf.open("hourly_sluice_pump_scada_2022_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d3_count += 1
                c = comp_map[row["compartment_code"]]
                zt = float(row["ext_tide_nap_cm"])
                zin = float(row["inner_canal_nap_cm"])
                qin = float(row["inflow_runoff_m3s"])
                qp = float(row["pump_discharge_m3s"])
                pstat = row["pump_status"]
                if pstat == "ACTIVE":
                    scada_active[c][0].append(zt - zin)
                    scada_active[c][1].append(qp)
                elif pstat == "STORM_EPISODE":
                    ep_id = row["storm_episode_id"]
                    ts = _parse_dt(row["timestamp_local"])
                    storm_eps_raw[c].setdefault(ep_id, []).append((ts, zt, qin, zin))

        scada = {
            c: dict(head_cm=np.array(scada_active[c][0], dtype=float), q_obs=np.array(scada_active[c][1], dtype=float))
            for c in COMPARTMENTS
        }
        hist_storms = {}
        for c in COMPARTMENTS:
            eps_c = []
            for ep_id in sorted(storm_eps_raw[c].keys()):
                rows_ep = sorted(storm_eps_raw[c][ep_id], key=lambda x: x[0])
                ext_arr = np.array([x[1] for x in rows_ep], dtype=float)
                qin_arr = np.array([x[2] for x in rows_ep], dtype=float)
                obs_rise = float(max(x[3] for x in rows_ep) - assets[c]["norm_canal_nap_cm"])
                eps_c.append(dict(ep_id=ep_id, ext_tide=ext_arr, inflow=qin_arr, obs_rise_cm=obs_rise))
            hist_storms[c] = eps_c

        # D5b: 72-Hour Design Storm Hydrograph
        design_raw = {c: [] for c in COMPARTMENTS}
        d5b_count = 0
        with io.TextIOWrapper(zf.open("storm_design_hydrograph_72h.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d5b_count += 1
                design_raw[row["compartment_code"]].append((
                    int(row["design_hour"]), float(row["ext_tide_nap_cm"]), float(row["inflow_runoff_m3s"])
                ))
        design_hydro = {}
        for c in COMPARTMENTS:
            rr = sorted(design_raw[c], key=lambda x: x[0])
            design_hydro[c] = (
                np.array([x[1] for x in rr], dtype=float),
                np.array([x[2] for x in rr], dtype=float),
            )

        # D4: Civil-Works Closeout Ledger
        contracts = []
        with io.TextIOWrapper(zf.open("civil_works_closeout_ledger_2023_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                plan_dt = _parse_date(row["planned_completion_date"])
                avail_fu = float((EXTRACT_DATE - plan_dt).days)
                if row["contract_status"] == "COMMISSIONED":
                    act_dt = _parse_date(row["commission_date"])
                    obs_t = float((act_dt - plan_dt).days)
                    ev = 1
                else:
                    obs_t = avail_fu
                    ev = 0
                contracts.append(dict(
                    contract_id=row["contract_id"],
                    compartment_code=comp_map[row["compartment_code"]],
                    work_class=row["work_class"],
                    permit_regime=row["permit_regime"],
                    avail_fu=avail_fu,
                    obs_t=max(1.0, obs_t),
                    event=ev,
                    is_mature=1 if avail_fu >= 730.0 else 0,
                ))

        # D5a: Capital Works Schedule 2026-2027
        projects = {c: [] for c in COMPARTMENTS}
        superseded_projects = 0
        active_project_count = 0
        with io.TextIOWrapper(zf.open("capital_works_schedule_2026_2027.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["schedule_status"] != "ACTIVE":
                    superseded_projects += 1
                    continue
                active_project_count += 1
                plan_dt = _parse_date(row["planned_completion_date"])
                sl_d = int((DEADLINE_DATE - plan_dt).days)
                projects[row["compartment_code"]].append(dict(
                    project_id=row["project_id"],
                    work_class=row["work_class"],
                    permit_regime=row["permit_regime"],
                    gain_cm=float(row["certified_freeboard_gain_cm"]),
                    slack_days=sl_d,
                    planned_date=plan_dt.isoformat(),
                ))

    return dict(
        assets=assets,
        segments=segments,
        bh_obs={
            c: {
                "SHALLOW": (np.array(bh_obs[c]["SHALLOW"][0], dtype=float), np.array(bh_obs[c]["SHALLOW"][1], dtype=float)),
                "DEEP": (np.array(bh_obs[c]["DEEP"][0], dtype=float), np.array(bh_obs[c]["DEEP"][1], dtype=float)),
            }
            for c in COMPARTMENTS
        },
        chloride=chloride,
        scada=scada,
        hist_storms=hist_storms,
        design_hydro=design_hydro,
        contracts=contracts,
        projects=projects,
        controls=dict(
            d1_gauge_rows=d1_count,
            d2_borehole_rows=d2_count,
            d2b_salinity_rows=d2b_count,
            d3_scada_rows=d3_count,
            d4_contract_rows=len(contracts),
            d5a_active_projects=active_project_count,
            d5a_superseded_projects=superseded_projects,
            d5b_design_storm_rows=d5b_count,
            d6_active_compartments=len(assets),
            d6_draft_compartments=draft_asset_count,
            d6_perimeter_segments=sum(len(v) for v in segments.values()),
        ),
    )


def _fit_slope(de, dh, method="ols_origin"):
    if method == "ols_origin":
        return float(np.dot(de, dh) / np.dot(de, de)), 0.0
    elif method == "ols_intercept":
        X = np.column_stack([np.ones_like(de), de])
        b = np.linalg.lstsq(X, dh, rcond=None)[0]
        return float(b[1]), float(b[0])
    elif method == "wls_inv_de":
        w = 1.0 / np.maximum(10.0, de)
        return float(np.sum(w * de * dh) / np.sum(w * de * de)), 0.0
    elif method == "median_ratio":
        return float(np.median(dh / de)), 0.0
    elif method == "huber":
        def loss(p):
            r = dh - (p[0] + p[1] * de)
            d = 2.5
            ar = np.abs(r)
            return float(np.sum(np.where(ar <= d, 0.5 * r * r, d * (ar - 0.5 * d))))
        res = minimize(loss, [0.0, float(np.dot(de, dh) / np.dot(de, de))], method="BFGS")
        return float(res.x[1]), float(res.x[0])
    elif method == "high_surge_only":
        m = de >= 180.0
        return float(np.dot(de[m], dh[m]) / np.dot(de[m], de[m])), 0.0
    raise ValueError(method)


def run_s1(data, mode="golden"):
    all_sh_de = np.concatenate([data["bh_obs"][c]["SHALLOW"][0] for c in COMPARTMENTS])
    all_sh_dh = np.concatenate([data["bh_obs"][c]["SHALLOW"][1] for c in COMPARTMENTS])
    all_dp_de = np.concatenate([data["bh_obs"][c]["DEEP"][0] for c in COMPARTMENTS])
    all_dp_dh = np.concatenate([data["bh_obs"][c]["DEEP"][1] for c in COMPARTMENTS])
    net_sh, _ = _fit_slope(all_sh_de, all_sh_dh, "ols_origin")
    net_dp, _ = _fit_slope(all_dp_de, all_dp_dh, "ols_origin")

    seep_cm, eff_dp, eff_sh, detail = {}, {}, {}, {}
    for c in COMPARTMENTS:
        a = data["assets"][c]
        de_des = a["design_surge_excess_cm"]
        w_km = a["w_deep_km"]
        w_cnt = a["w_deep_cnt"]
        sh_de, sh_dh = data["bh_obs"][c]["SHALLOW"]
        dp_de, dp_dh = data["bh_obs"][c]["DEEP"]
        all_de = np.concatenate([sh_de, dp_de])
        all_dh = np.concatenate([sh_dh, dp_dh])

        if mode in ("golden", "ols_origin", "ols_intercept", "wls_inv_de", "median_ratio", "huber", "high_surge_only"):
            mk = "ols_origin" if mode == "golden" else mode
            b_sh, a_sh = _fit_slope(sh_de, sh_dh, mk)
            b_dp, a_dp = _fit_slope(dp_de, dp_dh, mk)
            seep_cm[c] = float(w_km * (a_dp + b_dp * de_des) + (1.0 - w_km) * (a_sh + b_sh * de_des))
            eff_dp[c], eff_sh[c] = w_km * b_dp, (1.0 - w_km) * b_sh
            detail[c] = dict(b_sh=b_sh, b_dp=b_dp, w_deep_km=w_km, w_deep_cnt=w_cnt)
        elif mode == "pooled_by_layer":
            seep_cm[c] = float((w_km * net_dp + (1.0 - w_km) * net_sh) * de_des)
            eff_dp[c], eff_sh[c] = w_km * net_dp, (1.0 - w_km) * net_sh
        elif mode == "direct":
            seep_cm[c], eff_dp[c], eff_sh[c] = 0.0, 0.0, 0.0
        elif mode == "pooled_bh":
            b_all, _ = _fit_slope(all_de, all_dh, "ols_origin")
            seep_cm[c] = float(b_all * de_des)
            bh_sh = a["n_bh_dp"] / float(a["n_bh_sh"] + a["n_bh_dp"])
            eff_dp[c] = bh_sh * (b_all / max(0.05, bh_sh + 0.2 * (1.0 - bh_sh)))
            eff_sh[c] = max(0.0, b_all - eff_dp[c])
        elif mode == "ofs_count_share":
            b_sh, _ = _fit_slope(sh_de, sh_dh, "ols_origin")
            b_dp, _ = _fit_slope(dp_de, dp_dh, "ols_origin")
            seep_cm[c] = float((w_cnt * b_dp + (1.0 - w_cnt) * b_sh) * de_des)
            eff_dp[c], eff_sh[c] = w_cnt * b_dp, (1.0 - w_cnt) * b_sh
        elif mode == "over_s1":
            b_dp, _ = _fit_slope(dp_de, dp_dh, "ols_origin")
            seep_cm[c] = float(1.12 * b_dp * de_des)
            eff_dp[c], eff_sh[c] = 1.12 * b_dp, 0.0
        else:
            raise ValueError(mode)

    sq = []
    for c in COMPARTMENTS:
        cl = data["chloride"][c]
        pred_cl = CL_DEEP_FACTOR * (eff_dp[c] * cl["de"]) + 1.2 * (eff_sh[c] * cl["de"])
        sq.append((float(np.mean(pred_cl)) - float(np.mean(cl["cl_spike"]))) ** 2)
    return seep_cm, float(np.sqrt(np.mean(sq))), detail


def _replay(ext_tide, inflow, a, q_fn, step_sub=1, sluice_mode="exact"):
    n = len(ext_tide)
    vol = 0.0
    mx = 0.0
    a_cm = 100.0 * a["area_ha"]
    dt_s = 3600.0 / step_sub
    for h in range(n):
        t0, t1 = ext_tide[h], ext_tide[h + 1] if h + 1 < n else ext_tide[h]
        q0, q1 = inflow[h], inflow[h + 1] if h + 1 < n else inflow[h]
        for s in range(step_sub):
            frac = (s + 0.5) / step_sub if step_sub > 1 else 0.0
            zt = t0 + frac * (t1 - t0)
            qin = q0 + frac * (q1 - q0)
            zin = a["norm_canal_nap_cm"] + vol / a_cm
            if sluice_mode == "exact":
                qsl = a["q_sluice_m3s"] if zt < a["sluice_lock_nap_cm"] else 0.0
            elif sluice_mode == "dynamic_inner":
                qsl = a["q_sluice_m3s"] if zt < (zin - 5.0) else 0.0
            else:
                qsl = a["q_sluice_m3s"]
            qp = float(q_fn(max(0.0, zt - zin)))
            vol = max(0.0, vol + dt_s * (qin - qsl - qp))
            mx = max(mx, vol / a_cm)
    return float(mx)


def _fit_hq(heads, q_obs, a, method="hinge_quad"):
    h_nom = a["h_nom_cm"]
    qr = a["q_pump_rated_m3s"]
    ex = np.maximum(0.0, heads - h_nom)
    if method in ("golden", "hinge_quad"):
        X = np.column_stack([np.ones_like(ex), ex, ex ** 2])
        b = np.linalg.lstsq(X, q_obs, rcond=None)[0]
        return (lambda h, _b=b, _hn=h_nom, _qr=qr: float(np.clip(_b[0] + _b[1] * max(0.0, h - _hn) + _b[2] * (max(0.0, h - _hn) ** 2), 0.0, _qr))), b
    elif method == "hinge_linear":
        X = np.column_stack([np.ones_like(ex), ex])
        b = np.linalg.lstsq(X, q_obs, rcond=None)[0]
        return (lambda h, _b=b, _hn=h_nom, _qr=qr: float(np.clip(_b[0] + _b[1] * max(0.0, h - _hn), 0.0, _qr))), b
    elif method == "poly2_full":
        X = np.column_stack([np.ones_like(heads), heads, heads ** 2])
        b = np.linalg.lstsq(X, q_obs, rcond=None)[0]
        return (lambda h, _b=b, _qr=qr: float(np.clip(_b[0] + _b[1] * h + _b[2] * (h ** 2), 0.0, _qr))), b
    elif method == "huber_quad":
        def loss(p):
            r = q_obs - (p[0] + p[1] * ex + p[2] * (ex ** 2))
            d = 0.8
            ar = np.abs(r)
            return float(np.sum(np.where(ar <= d, 0.5 * r * r, d * (ar - 0.5 * d))))
        b0 = np.linalg.lstsq(np.column_stack([np.ones_like(ex), ex, ex ** 2]), q_obs, rcond=None)[0]
        b = minimize(loss, b0, method="BFGS").x
        return (lambda h, _b=b, _hn=h_nom, _qr=qr: float(np.clip(_b[0] + _b[1] * max(0.0, h - _hn) + _b[2] * (max(0.0, h - _hn) ** 2), 0.0, _qr))), b
    elif method == "binned_empirical":
        edges = np.linspace(110.0, 440.0, 14)
        centers = 0.5 * (edges[:-1] + edges[1:])
        means = np.array([
            float(np.mean(q_obs[(heads >= edges[i]) & (heads < edges[i + 1] + (1e-6 if i == len(centers) - 1 else 0.0))]))
            if np.any((heads >= edges[i]) & (heads < edges[i + 1] + (1e-6 if i == len(centers) - 1 else 0.0))) else qr
            for i in range(len(centers))
        ])
        return (lambda h, _c=centers, _m=means, _qr=qr: float(np.clip(np.interp(h, _c, _m), 0.0, _qr))), means
    elif method == "isotonic_pava":
        edges = np.linspace(110.0, 440.0, 17)
        centers = 0.5 * (edges[:-1] + edges[1:])
        means, wts = [], []
        for i in range(len(centers)):
            m = (heads >= edges[i]) & (heads < edges[i + 1] + (1e-6 if i == len(centers) - 1 else 0.0))
            means.append(float(np.mean(q_obs[m])) if np.any(m) else qr)
            wts.append(float(np.sum(m)) if np.any(m) else 1.0)
        iso = _pava_decreasing(means, wts)
        return (lambda h, _c=centers, _m=iso, _qr=qr: float(np.clip(np.interp(h, _c, _m), 0.0, _qr))), iso
    elif method == "nameplate":
        return (lambda h, _qr=qr: float(_qr)), None
    elif method == "zero_pump":
        return (lambda h: 0.0), None
    raise ValueError(method)


def run_s2(data, mode="golden"):
    storage_cm, sq, detail = {}, [], {}
    for c in COMPARTMENTS:
        a = data["assets"][c]
        sc = data["scada"][c]
        ext_t, q_in = data["design_hydro"][c]
        if mode in ("golden", "hinge_quad", "hinge_linear", "poly2_full", "huber_quad", "binned_empirical", "isotonic_pava"):
            q_fn, coef = _fit_hq(sc["head_cm"], sc["q_obs"], a, mode)
            storage_cm[c] = _replay(ext_t, q_in, a, q_fn, step_sub=1, sluice_mode="exact")
            if mode == "golden":
                lock_hrs = int(np.sum(ext_t >= a["sluice_lock_nap_cm"]))
                detail[c] = dict(lockout_hours=lock_hrs, q_at_350cm=float(q_fn(350.0)), coef=[float(x) for x in coef])
            for ep in data["hist_storms"][c]:
                sq.append((_replay(ep["ext_tide"], ep["inflow"], a, q_fn, step_sub=1, sluice_mode="exact") - ep["obs_rise_cm"]) ** 2)
        elif mode == "substep_15min":
            q_fn, _ = _fit_hq(sc["head_cm"], sc["q_obs"], a, "hinge_quad")
            storage_cm[c] = _replay(ext_t, q_in, a, q_fn, step_sub=4, sluice_mode="exact")
            for ep in data["hist_storms"][c]:
                sq.append((_replay(ep["ext_tide"], ep["inflow"], a, q_fn, step_sub=4, sluice_mode="exact") - ep["obs_rise_cm"]) ** 2)
        elif mode == "dynamic_sluice":
            q_fn, _ = _fit_hq(sc["head_cm"], sc["q_obs"], a, "hinge_quad")
            storage_cm[c] = _replay(ext_t, q_in, a, q_fn, step_sub=1, sluice_mode="dynamic_inner")
            for ep in data["hist_storms"][c]:
                sq.append((_replay(ep["ext_tide"], ep["inflow"], a, q_fn, step_sub=1, sluice_mode="dynamic_inner") - ep["obs_rise_cm"]) ** 2)
        elif mode == "direct":
            q_fn, _ = _fit_hq(sc["head_cm"], sc["q_obs"], a, "nameplate")
            storage_cm[c] = _replay(ext_t, q_in, a, q_fn, step_sub=1, sluice_mode="always_open")
            for ep in data["hist_storms"][c]:
                sq.append((_replay(ep["ext_tide"], ep["inflow"], a, q_fn, step_sub=1, sluice_mode="always_open") - ep["obs_rise_cm"]) ** 2)
        elif mode == "mean_tide":
            q_fn, _ = _fit_hq(sc["head_cm"], sc["q_obs"], a, "hinge_quad")
            mh = float(np.mean(ext_t) - a["norm_canal_nap_cm"])
            of = float(np.mean(ext_t < a["sluice_lock_nap_cm"]))
            qc = q_fn(mh) + of * a["q_sluice_m3s"]
            vol, mx = 0.0, 0.0
            a_cm = 100.0 * a["area_ha"]
            for qi in q_in:
                vol = max(0.0, vol + 3600.0 * (qi - qc))
                mx = max(mx, vol / a_cm)
            storage_cm[c] = float(mx)
            for ep in data["hist_storms"][c]:
                mh_e = float(np.mean(ep["ext_tide"]) - a["norm_canal_nap_cm"])
                of_e = float(np.mean(ep["ext_tide"] < a["sluice_lock_nap_cm"]))
                qc_e = q_fn(mh_e) + of_e * a["q_sluice_m3s"]
                v, m_e = 0.0, 0.0
                for qi in ep["inflow"]:
                    v = max(0.0, v + 3600.0 * (qi - qc_e))
                    m_e = max(m_e, v / a_cm)
                sq.append((m_e - ep["obs_rise_cm"]) ** 2)
        elif mode == "ofs_lockout_only":
            q_fn, _ = _fit_hq(sc["head_cm"], sc["q_obs"], a, "nameplate")
            storage_cm[c] = _replay(ext_t, q_in, a, q_fn, step_sub=1, sluice_mode="exact")
            for ep in data["hist_storms"][c]:
                sq.append((_replay(ep["ext_tide"], ep["inflow"], a, q_fn, step_sub=1, sluice_mode="exact") - ep["obs_rise_cm"]) ** 2)
        elif mode == "over_s2":
            q_fn, _ = _fit_hq(sc["head_cm"], sc["q_obs"], a, "zero_pump")
            storage_cm[c] = _replay(ext_t, q_in, a, q_fn, step_sub=1, sluice_mode="exact")
            for ep in data["hist_storms"][c]:
                sq.append((_replay(ep["ext_tide"], ep["inflow"], a, q_fn, step_sub=1, sluice_mode="exact") - ep["obs_rise_cm"]) ** 2)
        else:
            raise ValueError(mode)
    return storage_cm, float(np.sqrt(np.mean(sq))), detail


def _km_cdf(t, e, t_q):
    surv = 1.0
    for tt in np.unique(t[e == 1]):
        if tt > t_q:
            break
        n_r = float(np.sum(t >= tt))
        d_t = float(np.sum((t == tt) & (e == 1)))
        if n_r > 0:
            surv *= 1.0 - d_t / n_r
    return float(1.0 - surv)


def _fit_aft(t, e, X, dist="weibull"):
    p = X.shape[1]

    def nll(th):
        b = th[:p]
        sig = np.exp(float(np.clip(th[p], -2.5, 2.0)))
        z = (np.log(t) - X @ b) / sig
        if dist == "weibull":
            zc = np.clip(z, -25.0, 25.0)
            ez = np.exp(zc)
            ll = e * (zc - np.log(sig) - ez) + (1 - e) * (-ez)
        elif dist == "lognormal":
            sf = np.clip(_norm_sf(z), 1e-15, 1.0)
            ll = e * (-0.5 * z * z - 0.5 * np.log(2.0 * np.pi) - np.log(sig)) + (1 - e) * np.log(sf)
        elif dist == "loglogistic":
            zc = np.clip(z, -30.0, 30.0)
            l1p = np.logaddexp(0.0, zc)
            ll = e * (zc - np.log(sig) - 2.0 * l1p) + (1 - e) * (-l1p)
        else:
            raise ValueError(dist)
        return float(-np.sum(ll))

    init = np.zeros(p + 1)
    init[0] = float(np.log(np.median(t)))
    init[p] = -0.4
    res = minimize(nll, init, method="BFGS")
    b = res.x[:p]
    sig = float(np.exp(np.clip(res.x[p], -2.5, 2.0)))

    def cdf_fn(xr, tq):
        z = (np.log(max(1.0, tq)) - float(np.dot(xr, b))) / sig
        if dist == "weibull":
            return float(1.0 - np.exp(-np.exp(np.clip(z, -25.0, 25.0))))
        elif dist == "lognormal":
            return float(_norm_cdf(z))
        elif dist == "loglogistic":
            return float(1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0))))
        raise ValueError(dist)

    return cdf_fn, b, sig


def _fit_cox(t, e, X):
    p = X.shape[1]

    def neg_pl(b):
        lp = np.clip(X @ b, -20.0, 20.0)
        el = np.exp(lp)
        ll = 0.0
        for tt in np.unique(t[e == 1]):
            em = (t == tt) & (e == 1)
            ll += float(np.sum(lp[em])) - float(np.sum(em)) * np.log(max(1e-15, float(np.sum(el[t >= tt]))))
        return -ll

    b = minimize(neg_pl, np.zeros(p), method="BFGS").x
    el = np.exp(np.clip(X @ b, -20.0, 20.0))
    et = np.unique(t[e == 1])
    dh0 = np.array([float(np.sum((t == tt) & (e == 1))) / max(1e-15, float(np.sum(el[t >= tt]))) for tt in et])

    def cdf_fn(xr, tq):
        h0 = float(np.sum(dh0[et <= tq]))
        return float(1.0 - np.exp(-h0 * float(np.exp(np.clip(np.dot(xr, b), -20.0, 20.0)))))

    return cdf_fn


def run_s3(data, mode="golden"):
    rows = data["contracts"]
    t_all = np.array([r["obs_t"] for r in rows], dtype=float)
    e_all = np.array([r["event"] for r in rows], dtype=int)
    xd = np.array([1.0 if r["work_class"] == "DIKE_EARTHWORKS" else 0.0 for r in rows])
    xn = np.array([1.0 if r["permit_regime"] == "NATURA2000_REVIEW" else 0.0 for r in rows])
    X_int = np.column_stack([np.ones_like(xd), xd, xn, xd * xn])
    X_add = np.column_stack([np.ones_like(xd), xd, xn])
    X_cox = np.column_stack([xd, xn, xd * xn])

    params_out = {}
    if mode in ("golden", "weibull_int"):
        cdf_m, b, sig = _fit_aft(t_all, e_all, X_int, "weibull")
        params_out = dict(beta=[float(x) for x in b], scale_sigma=float(sig), shape_k=float(1.0 / sig))
        p_fn = lambda wc, pr, sl: cdf_m([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                         float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "weibull_add":
        cdf_m, _, _ = _fit_aft(t_all, e_all, X_add, "weibull")
        p_fn = lambda wc, pr, sl: cdf_m([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW")], sl)
    elif mode == "lognormal_int":
        cdf_m, _, _ = _fit_aft(t_all, e_all, X_int, "lognormal")
        p_fn = lambda wc, pr, sl: cdf_m([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                         float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "loglogistic_int":
        cdf_m, _, _ = _fit_aft(t_all, e_all, X_int, "loglogistic")
        p_fn = lambda wc, pr, sl: cdf_m([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                         float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "cox_breslow":
        cdf_m = _fit_cox(t_all, e_all, X_cox)
        p_fn = lambda wc, pr, sl: cdf_m([float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                         float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "stratum_km":
        def p_fn(wc, pr, sl):
            m = np.array([(r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
            return _km_cdf(t_all[m], e_all[m], sl)
    elif mode == "mature_empirical":
        def p_fn(wc, pr, sl):
            m = np.array([(r["is_mature"] == 1) and (r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
            return float(np.mean((e_all[m] == 1) & (t_all[m] <= sl)))
    elif mode == "direct":
        p_fn = lambda wc, pr, sl: 1.0
    elif mode == "pooled_km":
        p_fn = lambda wc, pr, sl: _km_cdf(t_all, e_all, sl)
    elif mode == "ofs_closed_only":
        def p_fn(wc, pr, sl):
            m = np.array([(r["event"] == 1) and (r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
            return float(np.mean(t_all[m] <= sl))
    elif mode == "over_s3":
        p_fn = lambda wc, pr, sl: 0.0
    else:
        raise ValueError(mode)

    capex_cm = {}
    proj_detail = []
    for c in COMPARTMENTS:
        tot = 0.0
        for p in data["projects"][c]:
            prob = p_fn(p["work_class"], p["permit_regime"], p["slack_days"])
            exp_g = p["gain_cm"] * prob
            tot += exp_g
            if mode == "golden":
                proj_detail.append(dict(
                    project_id=p["project_id"], compartment_code=c, work_class=p["work_class"],
                    permit_regime=p["permit_regime"], planned_date=p["planned_date"],
                    slack_days=p["slack_days"], gain_cm=p["gain_cm"],
                    prob_on_time=prob, expected_gain_cm=exp_g,
                ))
        capex_cm[c] = float(tot)

    strata = [
        ("PUMP_BOOSTER", "STANDARD_PERMIT"),
        ("DIKE_EARTHWORKS", "STANDARD_PERMIT"),
        ("PUMP_BOOSTER", "NATURA2000_REVIEW"),
        ("DIKE_EARTHWORKS", "NATURA2000_REVIEW"),
    ]
    sq = []
    for wc, pr in strata:
        m = np.array([(r["is_mature"] == 1) and (r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
        obs_180 = 100.0 * float(np.mean((e_all[m] == 1) & (t_all[m] <= 180.0)))
        pred_180 = 100.0 * p_fn(wc, pr, 180.0)
        sq.append((pred_180 - obs_180) ** 2)
    return capex_cm, float(np.sqrt(np.mean(sq))), dict(params=params_out, projects=proj_detail)


def tier_of(fb):
    if fb < TIER_LINES[0]:
        return "Emergency Reinforcement"
    elif fb < TIER_LINES[1]:
        return "Scheduled Reinforcement"
    return "Compliant"


def assemble_figures(data, c1, c2, c3):
    fb = {}
    for c in COMPARTMENTS:
        a = data["assets"][c]
        fb[c] = float((a["crest_nap_cm"] - a["design_datum_nap_cm"]) - c1[c] - c2[c] + c3[c])
    figs = {
        "C1_albl_seepage_head_cm": float(c1["ALBL-NOORD"]),
        "C2_krim_pump_storage_cm": float(c2["KRIM-OOST"]),
        "C3_voor_minus_putt_capex_spread_cm": float(c3["VOOR-WEST"] - c3["PUTT-MIDD"]),
    }
    for c in COMPARTMENTS:
        figs[f"A_{c.replace('-', '_')}"] = fb[c]
    figs["A_emergency_group_mean_cm"] = float(np.mean([fb[c] for c in ("ALBL-NOORD", "KRIM-OOST", "PUTT-MIDD")]))
    figs["A_compliant_group_mean_cm"] = float(np.mean([fb[c] for c in ("VOOR-WEST", "HOEK-ZUID")]))
    figs["A_network_mean_freeboard_cm"] = float(np.mean([fb[c] for c in COMPARTMENTS]))
    figs["A_total_compliance_deficit_cm"] = float(sum(max(0.0, 55.0 - fb[c]) for c in COMPARTMENTS))
    return fb, figs


def solve_all(zip_path=TARGET_ZIP):
    data = load_from_zip(zip_path)
    c1_g, f1_g, s1_det = run_s1(data, "golden")
    c2_g, f2_g, s2_det = run_s2(data, "golden")
    c3_g, f3_g, s3_det = run_s3(data, "golden")
    gold_fb, gold_figs = assemble_figures(data, c1_g, c2_g, c3_g)

    s1_vars = ["ols_origin", "ols_intercept", "wls_inv_de", "median_ratio", "huber", "high_surge_only", "pooled_by_layer"]
    s2_vars = ["hinge_quad", "hinge_linear", "poly2_full", "huber_quad", "binned_empirical", "isotonic_pava", "substep_15min", "dynamic_sluice"]
    s3_vars = ["weibull_int", "weibull_add", "lognormal_int", "loglogistic_int", "cox_breslow", "stratum_km", "mature_empirical"]

    s1_c = {m: run_s1(data, m)[0] for m in s1_vars}
    s2_c = {m: run_s2(data, m)[0] for m in s2_vars}
    s3_c = {m: run_s3(data, m)[0] for m in s3_vars}

    oat_variants = {}
    for m in s1_vars:
        oat_variants[f"s1_{m}"] = assemble_figures(data, s1_c[m], s2_c["hinge_quad"], s3_c["weibull_int"])[1]
    for m in s2_vars:
        oat_variants[f"s2_{m}"] = assemble_figures(data, s1_c["ols_origin"], s2_c[m], s3_c["weibull_int"])[1]
    for m in s3_vars:
        oat_variants[f"s3_{m}"] = assemble_figures(data, s1_c["ols_origin"], s2_c["hinge_quad"], s3_c[m])[1]

    gold_tiers = {c: tier_of(gold_fb[c]) for c in COMPARTMENTS}
    gold_rank = sorted(COMPARTMENTS, key=lambda c: gold_fb[c])
    cart_min = {k: float("inf") for k in gold_figs}
    cart_max = {k: float("-inf") for k in gold_figs}
    sched_cart_min = float("inf")
    sched_cart_max = float("-inf")
    cart_flips = 0
    cart_rank_swaps = 0
    for m1 in s1_vars:
        for m2 in s2_vars:
            for m3 in s3_vars:
                fb_v, fg_v = assemble_figures(data, s1_c[m1], s2_c[m2], s3_c[m3])
                if any(tier_of(fb_v[c]) != gold_tiers[c] for c in COMPARTMENTS):
                    cart_flips += 1
                if sorted(COMPARTMENTS, key=lambda c: fb_v[c]) != gold_rank:
                    cart_rank_swaps += 1
                sm = 0.5 * (fb_v["SCHI-DOCK"] + fb_v["BIES-RIV"])
                sched_cart_min = min(sched_cart_min, sm)
                sched_cart_max = max(sched_cart_max, sm)
                for k, v in fg_v.items():
                    cart_min[k] = min(cart_min[k], v)
                    cart_max[k] = max(cart_max[k], v)

    # Shortcut & falsification comparisons
    routes = {}
    route_specs = [
        ("golden", "golden", "golden", "golden"),
        ("direct", "direct", "direct", "direct"),
        ("reflex", "pooled_bh", "mean_tide", "pooled_km"),
        ("s1_lost", "pooled_bh", "golden", "golden"),
        ("s2_lost", "golden", "mean_tide", "golden"),
        ("s3_lost", "golden", "golden", "pooled_km"),
        ("ofs_s1", "ofs_count_share", "golden", "golden"),
        ("ofs_s2", "golden", "ofs_lockout_only", "golden"),
        ("ofs_s3", "golden", "golden", "ofs_closed_only"),
        ("ofs_all", "ofs_count_share", "ofs_lockout_only", "ofs_closed_only"),
        ("over_all", "over_s1", "over_s2", "over_s3"),
    ]
    for rname, m1, m2, m3 in route_specs:
        r1, rf1, _ = run_s1(data, m1)
        r2, rf2, _ = run_s2(data, m2)
        r3, rf3, _ = run_s3(data, m3)
        rfb, rfg = assemble_figures(data, r1, r2, r3)
        comp_f = float(np.mean([rf1 / max(0.5, f1_g), rf2 / max(0.2, f2_g), rf3 / max(0.5, f3_g)]))
        routes[rname] = dict(
            c1=r1, c2=r2, c3=r3, freeboard=rfb, figures=rfg,
            tiers={c: tier_of(rfb[c]) for c in COMPARTMENTS},
            f1=rf1, f2=rf2, f3=rf3, composite_f=comp_f,
        )

    return dict(
        data=data,
        c1=c1_g, c2=c2_g, c3=c3_g,
        s1_detail=s1_det, s2_detail=s2_det, s3_detail=s3_det,
        freeboard=gold_fb,
        figures=gold_figs,
        tiers=gold_tiers,
        oat_variants=oat_variants,
        cart_min=cart_min,
        cart_max=cart_max,
        sched_cart_band=[float(sched_cart_min), float(sched_cart_max)],
        cart_n=len(s1_vars) * len(s2_vars) * len(s3_vars),
        cart_flips=cart_flips,
        cart_rank_swaps=cart_rank_swaps,
        routes=routes,
    )


if __name__ == "__main__":
    res = solve_all()
    print(f"Independent zip-only solve PASS | Cartesian flips: {res['cart_flips']}/{res['cart_n']}")
    for c in sorted(COMPARTMENTS, key=lambda x: res["freeboard"][x]):
        print(
            f"  {c:10s}: C1={res['c1'][c]:5.2f} C2={res['c2'][c]:5.2f} C3={res['c3'][c]:5.2f} "
            f"FB={res['freeboard'][c]:5.2f} [{res['cart_min']['A_'+c.replace('-','_')]:5.2f}, {res['cart_max']['A_'+c.replace('-','_')]:5.2f}] "
            f"({res['tiers'][c]})"
        )
