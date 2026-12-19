#!/usr/bin/env python3
"""Golden deliverables generator for dr_task2 Architecture 9 (v9).

Builds the exact three requested deliverables under dr_task2/golden/:
  1. viesr_2027_facility_compliance_register.csv
  2. viesr_2027_containment_order_dossier.html
  3. viesr_2027_compliance_audit_workbook.xlsx (normalized via postprocess.py)
"""

import csv
import datetime as dt
import html as html_lib
import os
import sys

import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

CALL_SENTENCE = (
    "Certify FAC-01 (Beveren Chlor-Alkali Works), FAC-02 (Kallo Fluoropolymer Park), "
    "FAC-04 (Doel Sulfuric Acid Works), FAC-07 (Evergem Metal-Finishing Works), "
    "FAC-09 (Rieme Petrochemical Basin), and FAC-10 (Sint-Kruis-Winkel Gypsum Depot) "
    "for 2027 Mandatory Continuous Containment Orders, while clearing the remaining eight "
    "corridor facilities (FAC-03, FAC-05, FAC-06, FAC-08, FAC-11, FAC-12, FAC-13, and FAC-14)."
)


def _utc_dt(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def _facility_rows(diag):
    s1 = diag["s1"]["gold"]
    s2 = diag["s2"]["golden"]
    s3 = diag["s3"]["golden"]
    rows = []
    for f in core.FACILITIES:
        fid, name, cluster = f[0], f[1], f[2]
        x_km, y_km = f[3], f[4]
        cap1, cap2, cap3 = f[5], f[6], f[7]
        vent = f[18]
        v1 = int(round(s1[fid]))
        v2 = float(s2[fid])
        v3 = float(s3[fid])
        b1 = v1 >= cap1
        b2 = v2 >= cap2
        b3 = v3 >= cap3
        gates = []
        if b1:
            gates.append("Gate1_Perimeter_Vapor")
        if b2:
            gates.append("Gate2_Chemical_Yard")
        if b3:
            gates.append("Gate3_CEMS_Regime")
        mcco = bool(b1 or b2 or b3)
        permit_classes = {
            "FAC-01": "VLAREM_CLASS_1A", "FAC-02": "VLAREM_CLASS_1B", "FAC-03": "VLAREM_CLASS_1A",
            "FAC-04": "VLAREM_CLASS_1A", "FAC-05": "VLAREM_CLASS_1B", "FAC-06": "VLAREM_CLASS_1B",
            "FAC-07": "VLAREM_CLASS_1B", "FAC-08": "VLAREM_CLASS_1A", "FAC-09": "VLAREM_CLASS_1A",
            "FAC-10": "VLAREM_CLASS_1B", "FAC-11": "VLAREM_CLASS_1A", "FAC-12": "VLAREM_CLASS_1B",
            "FAC-13": "VLAREM_CLASS_1A", "FAC-14": "VLAREM_CLASS_1B",
        }
        rows.append({
            "facility_id": fid,
            "facility_name": name,
            "cluster": cluster,
            "x_km": x_km,
            "y_km": y_km,
            "permit_class": permit_classes[fid],
            "g1_val": v1,
            "g1_cap": int(cap1),
            "g1_margin": int(v1 - cap1),
            "g1_breach": b1,
            "g2_val": round(v2, 2),
            "g2_cap": round(cap2, 1),
            "g2_margin": round(v2 - cap2, 2),
            "g2_breach": b2,
            "g3_val": round(v3, 2),
            "g3_cap": round(cap3, 1),
            "g3_margin": round(v3 - cap3, 2),
            "g3_breach": b3,
            "breached_gates": ";".join(gates) if gates else "NONE",
            "mcco_order": mcco,
        })
    return rows


def _write_register_csv(golden_dir, rows):
    path = os.path.join(golden_dir, "viesr_2027_facility_compliance_register.csv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "facility_id", "facility_name", "cluster", "permit_class",
            "gate1_attributed_events", "gate1_ceiling", "gate1_margin_events", "gate1_breach",
            "gate2_uncontained_chem_yard_pct", "gate2_ceiling_pct", "gate2_margin_pct", "gate2_breach",
            "gate3_off_regime_shift_pct", "gate3_ceiling_pct", "gate3_margin_pct", "gate3_breach",
            "breached_gates", "mcco_2027_order", "certification_call",
        ])
        for r in rows:
            w.writerow([
                r["facility_id"], r["facility_name"], r["cluster"], r["permit_class"],
                r["g1_val"], r["g1_cap"], r["g1_margin"], "YES" if r["g1_breach"] else "NO",
                f"{r['g2_val']:.2f}", f"{r['g2_cap']:.1f}", f"{r['g2_margin']:.2f}", "YES" if r["g2_breach"] else "NO",
                f"{r['g3_val']:.2f}", f"{r['g3_cap']:.1f}", f"{r['g3_margin']:.2f}", "YES" if r["g3_breach"] else "NO",
                r["breached_gates"], "YES" if r["mcco_order"] else "NO", CALL_SENTENCE,
            ])
    return path


def _svg_hbar_chart(title, items, cap_line, unit_label, max_val):
    """Build a crisp inline SVG horizontal bar chart with statutory threshold line."""
    width = 680
    left_pad = 155
    right_pad = 72
    top_pad = 36
    row_h = 24
    chart_w = width - left_pad - right_pad
    height = top_pad + len(items) * row_h + 32

    def sx(v):
        return left_pad + (min(max(v, 0.0), max_val) / max_val) * chart_w

    lines = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{html_lib.escape(title)}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff" rx="6"/>',
        f'<text x="{left_pad}" y="22" font-size="13" font-weight="600" fill="#172b4d">{html_lib.escape(title)}</text>',
    ]
    # Grid ticks
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        tv = frac * max_val
        gx = sx(tv)
        lines.append(f'<line x1="{gx:.1f}" y1="{top_pad - 4}" x2="{gx:.1f}" y2="{height - 22}" stroke="#e6ecf2" stroke-width="1"/>')
        lbl = f"{tv:.0f}" if max_val >= 20 else f"{tv:.1f}"
        lines.append(f'<text x="{gx:.1f}" y="{height - 7}" font-size="10" fill="#5e6c84" text-anchor="middle">{lbl} {html_lib.escape(unit_label)}</text>')

    # Bars
    for idx, (label, val, breach, cap_i) in enumerate(items):
        y = top_pad + idx * row_h + 4
        bw = max(2.0, sx(val) - left_pad)
        fill = "#b91c1c" if breach else "#2b6cb0"
        lines.append(f'<text x="{left_pad - 8}" y="{y + 12}" font-size="11" fill="#1b2430" text-anchor="end">{html_lib.escape(label)}</text>')
        lines.append(f'<rect x="{left_pad}" y="{y}" width="{bw:.1f}" height="15" fill="{fill}" rx="2"/>')
        vtxt = f"{val:.0f}" if unit_label == "events" else f"{val:.2f}%"
        lines.append(f'<text x="{left_pad + bw + 6:.1f}" y="{y + 12}" font-size="10.5" font-weight="{600 if breach else 400}" fill="{fill}">{vtxt}</text>')

    # Statutory threshold line
    cx = sx(cap_line)
    lines.append(f'<line x1="{cx:.1f}" y1="{top_pad - 6}" x2="{cx:.1f}" y2="{height - 20}" stroke="#991b1b" stroke-width="1.6" stroke-dasharray="4,3"/>')
    clbl = f"Ceiling {cap_line:.0f}" if unit_label == "events" else f"Ceiling {cap_line:.1f}%"
    lines.append(f'<text x="{cx + 4:.1f}" y="{top_pad + 6}" font-size="10" font-weight="600" fill="#991b1b">{clbl}</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def _write_dossier_html(golden_dir, rows, diag):
    path = os.path.join(golden_dir, "viesr_2027_containment_order_dossier.html")
    s1 = diag["s1"]
    s2 = diag["s2"]
    s3 = diag["s3"]

    g1_items = [(f"{r['facility_id']} ({r['cluster'][:3]})", float(r["g1_val"]), r["g1_breach"], r["g1_cap"]) for r in rows]
    g2_items = [(f"{r['facility_id']} ({r['cluster'][:3]})", float(r["g2_val"]), r["g2_breach"], r["g2_cap"]) for r in rows]
    g3_items = [(f"{r['facility_id']} ({r['cluster'][:3]})", float(r["g3_val"]), r["g3_breach"], r["g3_cap"]) for r in rows]

    svg_g1 = _svg_hbar_chart("Gate 1: Attributed 2026 Acute Perimeter Vapor Episodes (2D Back-Trajectory)", g1_items, 26.0, "events", 45.0)
    svg_g2 = _svg_hbar_chart("Gate 2: Uncontained Active Chemical-Handling Yard Share (Topographic Routing)", g2_items, 15.0, "%", 35.0)
    svg_g3 = _svg_hbar_chart("Gate 3: Off-Regime Multi-Analyte CEMS Shift Share (High-Breakdown MLTS)", g3_items, 10.0, "%", 28.0)

    tbl_rows = []
    for r in rows:
        badge = '<span class="badge badge-mcco">MCCO ORDER</span>' if r["mcco_order"] else '<span class="badge badge-clear">CLEARED</span>'
        g1_cls = "breach-cell" if r["g1_breach"] else ""
        g2_cls = "breach-cell" if r["g2_breach"] else ""
        g3_cls = "breach-cell" if r["g3_breach"] else ""
        tbl_rows.append(
            f'<tr data-cluster="{r["cluster"]}" data-status="{"MCCO" if r["mcco_order"] else "CLEARED"}">'
            f'<td><strong>{r["facility_id"]}</strong></td>'
            f'<td>{html_lib.escape(r["facility_name"])}</td>'
            f'<td>{r["cluster"]}</td>'
            f'<td class="num {g1_cls}">{r["g1_val"]} / {r["g1_cap"]}</td>'
            f'<td class="num {g2_cls}">{r["g2_val"]:.2f}% / {r["g2_cap"]:.1f}%</td>'
            f'<td class="num {g3_cls}">{r["g3_val"]:.2f}% / {r["g3_cap"]:.1f}%</td>'
            f'<td>{html_lib.escape(r["breached_gates"])}</td>'
            f'<td>{badge}</td>'
            f'</tr>'
        )

    # Shortcut comparison summary
    s1_pair_gold = 100.0 * s1["pdis_gold"]
    s1_pair_lag0 = 100.0 * s1["pdis_lag0"]
    s1_turn_gold = 100.0 * s1["tconf_gold"]
    s1_turn_lag0 = 100.0 * s1["tconf_lag0"]
    s2_sump_gold = 100.0 * s2["sump_err"]["golden"]
    s2_sump_vor = 100.0 * s2["sump_err"]["voronoi"]
    s2_sump_pln = 100.0 * s2["sump_err"]["planar"]
    s3_core_gold = s3["fals_err"]["golden"]
    s3_core_ols = s3["fals_err"]["ols_cls"]
    s3_core_irls = s3["fals_err"]["irls_mcd"]
    s3_core_raw = s3["fals_err"]["raw_mcd"]

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>VIESR 2027 Mandatory Continuous Containment Order Inspection Dossier</title>
<style>
  :root {{
    --navy: #172b4d; --slate: #42526e; --bg: #f4f6f9; --card: #ffffff;
    --red: #b91c1c; --red-bg: #fef2f2; --green: #166534; --green-bg: #f0fdf4;
    --border: #d5dde6;
  }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: "Segoe UI", -apple-system, Arial, sans-serif; color: #1b2430; background: var(--bg); margin: 0; padding: 24px 32px; line-height: 1.48; }}
  .container {{ max-width: 1180px; margin: 0 auto; }}
  header {{ border-bottom: 3px solid var(--navy); padding-bottom: 12px; margin-bottom: 20px; }}
  h1 {{ margin: 0 0 6px 0; font-size: 22px; color: var(--navy); }}
  .sub {{ font-size: 12.5px; color: var(--slate); }}
  .decision-banner {{ background: #fff5f5; border-left: 5px solid var(--red); border-radius: 6px; padding: 16px 20px; margin-bottom: 22px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
  .decision-banner h2 {{ margin: 0 0 6px 0; font-size: 15px; text-transform: uppercase; letter-spacing: 0.4px; color: var(--red); }}
  .decision-banner p {{ margin: 0; font-size: 14.5px; font-weight: 600; color: #1b2430; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 22px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 14px 16px; }}
  .kpi .klabel {{ font-size: 11.5px; color: var(--slate); text-transform: uppercase; letter-spacing: 0.3px; }}
  .kpi .kval {{ font-size: 22px; font-weight: 700; color: var(--navy); margin-top: 4px; }}
  .kpi .knote {{ font-size: 11.5px; color: var(--slate); margin-top: 2px; }}
  section.card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 18px 22px; margin-bottom: 22px; }}
  section.card h2 {{ margin: 0 0 10px 0; font-size: 16px; color: var(--navy); border-bottom: 1px solid #e6ecf2; padding-bottom: 6px; }}
  .filters {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; align-items: center; font-size: 12.5px; }}
  .filters button {{ border: 1px solid var(--border); background: #fff; color: var(--navy); padding: 5px 12px; border-radius: 4px; cursor: pointer; font-size: 12px; }}
  .filters button.active {{ background: var(--navy); color: #fff; border-color: var(--navy); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th, td {{ border-bottom: 1px solid #e6ecf2; padding: 7px 9px; text-align: left; }}
  th {{ background: #eef3f8; color: var(--navy); font-weight: 600; cursor: pointer; user-select: none; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  td.breach-cell {{ color: var(--red); font-weight: 700; background: var(--red-bg); }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: 700; }}
  .badge-mcco {{ background: var(--red-bg); color: var(--red); border: 1px solid #fca5a5; }}
  .badge-clear {{ background: var(--green-bg); color: var(--green); border: 1px solid #bbf7d0; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
  .callout {{ background: #f8fafc; border-left: 3px solid #2b6cb0; padding: 10px 14px; font-size: 12.5px; margin-top: 10px; }}
  footer {{ font-size: 11.5px; color: var(--slate); border-top: 1px solid var(--border); padding-top: 10px; margin-top: 16px; }}
  @media (max-width: 900px) {{ .kpi-row, .grid-2 {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>VIESR 2027 Mandatory Continuous Containment Order Inspection Dossier</h1>
    <div class="sub">
      Vlaamse Industriele Emissie- en Saneringsraad (Antwerp-Beveren-Gent-Zelzate Industrial Corridor) |
      Archive Close: 2026-12-31 23:59:59 CET | Governing Basis: Memo VIESR-2026-M19 &amp; Register VIESR-REG-2026-Q4 |
      Prepared: 2027-01-07 by Bram Vermeulen
    </div>
  </header>

  <div class="decision-banner">
    <h2>Certified 2027 MCCO Determination</h2>
    <p>{html_lib.escape(CALL_SENTENCE)}</p>
  </div>

  <div class="kpi-row">
    <div class="kpi">
      <div class="klabel">Certified MCCO Roster</div>
      <div class="kval">6 of 14 Sites</div>
      <div class="knote">2 breaching per statutory gate (logical OR)</div>
    </div>
    <div class="kpi">
      <div class="klabel">Gate 1 Breaches (Vapor)</div>
      <div class="kval">FAC-02, FAC-09</div>
      <div class="knote">39 &amp; 39 events/yr (Cap 26); FAC-11 cleared at 15/24</div>
    </div>
    <div class="kpi">
      <div class="klabel">Gate 2 Breaches (Yard)</div>
      <div class="kval">FAC-04, FAC-10</div>
      <div class="knote">29.04% &amp; 25.33% uncontained (Cap 15.0%); FAC-06 cleared at 5.04%</div>
    </div>
    <div class="kpi">
      <div class="klabel">Gate 3 Breaches (CEMS)</div>
      <div class="kval">FAC-01, FAC-07</div>
      <div class="knote">23.02% &amp; 19.00% off-regime (Cap 10.0%); FAC-13 cleared at 4.85%</div>
    </div>
  </div>

  <section class="card">
    <h2>1. Interactive 14-Facility Corridor Compliance Register</h2>
    <div class="filters">
      <span><strong>Filter roster:</strong></span>
      <button class="active" onclick="filterRows('ALL', this)">All 14 Facilities</button>
      <button onclick="filterRows('MCCO', this)">Certified MCCO (6)</button>
      <button onclick="filterRows('CLEARED', this)">Cleared (8)</button>
      <button onclick="filterRows('ANTWERP_WEST', this)">Antwerp West</button>
      <button onclick="filterRows('ANTWERP_EAST', this)">Antwerp East</button>
      <button onclick="filterRows('GENT_NORTH', this)">Gent North</button>
      <button onclick="filterRows('GENT_SOUTH', this)">Gent South</button>
    </div>
    <table id="rosterTable">
      <thead>
        <tr>
          <th onclick="sortTable(0)">Facility ID</th>
          <th onclick="sortTable(1)">Facility Name</th>
          <th onclick="sortTable(2)">Cluster</th>
          <th onclick="sortTable(3)" style="text-align:right">Gate 1 (Events / Cap)</th>
          <th onclick="sortTable(4)" style="text-align:right">Gate 2 (Uncont. % / Cap)</th>
          <th onclick="sortTable(5)" style="text-align:right">Gate 3 (Off-Regime % / Cap)</th>
          <th>Breached Statutory Gate</th>
          <th>2027 Order Status</th>
        </tr>
      </thead>
      <tbody>
        {"".join(tbl_rows)}
      </tbody>
    </table>
    <div class="callout">
      <strong>Scope &amp; Conformance Basis:</strong> Closed 2026 archive totals 14 VLAREM-II facilities, 223 unique acute corridor vapor episodes (294 station arrivals excluding 16 CAL_SPAN checks), 8,844 RTK/LiDAR yard elevation points across 14 distinct active chemical-handling polygons, 476 valid storm-sump inflows across 34 rainstorms (excluding 12 AUDIT_HOLD rows), and 10,915 valid non-turnaround CEMS operating shifts (excluding CAL_SPAN and MAINT_TURNAROUND rows). Port of Antwerp-Bruges berth dredging permits and Scheldt lock barge transit bulletins are outside regulated VIESR scope.
    </div>
  </section>

  <section class="card">
    <h2>2. Gate 1 - Ambient Perimeter Acute Vapor Attribution (2D Curved-Breeze Linkage)</h2>
    {svg_g1}
    <p style="font-size:13px; margin-top:10px;">
      Backward 2D Lagrangian trajectory integration (RK2 midpoint, 10-minute step, IDW p=2 across all four regional Flemish meteorological masts after interpolating brief single-mast TELEM_DROP gaps) attributes <strong>39 episodes</strong> to FAC-02 (Kallo Fluoropolymer Park, +13 above Cap1 = 26) and <strong>39 episodes</strong> to FAC-09 (Rieme Petrochemical Basin, +13 above Cap1 = 26), while clearing FAC-11 (Hemiksem Specialty Amines) at <strong>15 episodes</strong> (-9 below Cap1 = 24).
    </p>
    <div class="callout">
      <strong>Cross-Record Verification:</strong> Arrival-time straight-line upwind attribution hits a real corridor facility on 99.6% of episodes yet misattributes curved nocturnal Scheldt breezes onto opposite-bank sites (FAC-02 = 14, FAC-09 = 11, false positive FAC-11 = 35). Sequential two-station corridor crossings disagree on {s1_pair_lag0:.1f}% of pairs under lag-0 straight-line winds versus {s1_pair_gold:.1f}% under 2D back-trajectory integration, and lag-0 attributes {s1_turn_lag0:.2f}% of episodes to facilities offline in scheduled turnaround versus {s1_turn_gold:.2f}% under 2D back-trajectory linkage.
    </div>
  </section>

  <section class="card">
    <h2>3. Gate 2 - Active Chemical-Handling Yard Stormwater Containment</h2>
    {svg_g2}
    <p style="font-size:13px; margin-top:10px;">
      Interpolating each facility's irregular RTK/LiDAR point cloud (m TAW) onto a continuous terrain grid with Priority-Flood depression-overflow conditioning and D8 overland flow routing into registered RETENTION_INLET versus CANAL_CULVERT assets places <strong>FAC-04 (Doel Sulfuric Acid Works) at 29.04% uncontained</strong> (+14.04 pp above the 15.0% ceiling) and <strong>FAC-10 (Sint-Kruis-Winkel Gypsum Depot) at 25.33% uncontained</strong> (+10.33 pp above 15.0%), while clearing <strong>FAC-06 (Langerbrugge Waste Incinerator) at 5.04% uncontained</strong> (-9.96 pp below 15.0%).
    </p>
    <div class="callout">
      <strong>Cross-Record Verification:</strong> Nearest-drain Voronoi (FAC-04 11.85%, FAC-10 11.85%, false positive FAC-06 38.81%) and global planar yard slopes (11.85%, 11.85%, 38.07%) miss gently curved polder differential subsidence divides across the corridor's six parcel orientations. Comparing predicted total retention-basin capture against 34 observed Flemish rainstorms in facility_storm_sump_logs_2026.csv yields {s2_sump_gold:.1f}% relative RMSE for Priority-Flood topographic routing versus {s2_sump_vor:.1f}% for Voronoi and {s2_sump_pln:.1f}% for global planar slopes. Raw unconditioned D8 without depression overflow traps cells inside 6-9 cm pavement puddles (12.59%, 16.15%, 29.04%).
    </div>
  </section>

  <section class="card">
    <h2>4. Gate 3 - Multi-Analyte CEMS Normal Operating Regime Screening</h2>
    {svg_g3}
    <p style="font-size:13px; margin-top:10px;">
      High-breakdown joint multivariate regression and scatter screening (Multivariate Least Trimmed Squares, h = 0.65, evaluated at the statutory 99% chi-square boundary df = 5, critical value 15.086) over the five continuous analytes (SO2, NOx, CO, HCl, TOC) conditioned on shift steam load and 8-hour regional ambient temperature certifies <strong>FAC-01 (Beveren Chlor-Alkali Works) at 23.02% off-regime shifts</strong> (+13.02 pp above 10.0%) and <strong>FAC-07 (Evergem Metal-Finishing Works) at 19.00% off-regime shifts</strong> (+9.00 pp above 10.0%), while clearing <strong>FAC-13 (Kieldrecht Tank-Cleaning Depot) at 4.85%</strong> (-5.15 pp below 10.0%).
    </p>
    <div class="callout">
      <strong>Cross-Record Verification:</strong> Standard univariate Z-scores ({s3['uni_z']['FAC-01']:.2f}% / {s3['uni_z']['FAC-07']:.2f}%), OLS plus classical Mahalanobis ({s3['ols_cls']['FAC-01']:.2f}% / {s3['ols_cls']['FAC-07']:.2f}%), OLS plus Fast-MCD ({s3['ols_mcd']['FAC-01']:.2f}% / {s3['ols_mcd']['FAC-07']:.2f}%), and coordinate-wise Tukey-Biweight IRLS plus Fast-MCD ({s3['irls_mcd']['FAC-01']:.2f}% / {s3['irls_mcd']['FAC-07']:.2f}%) are masked by high-load off-stoichiometric shifts that pull regression slopes, whereas unconditional Fast-MCD ({s3['raw_mcd']['FAC-13']:.2f}%) falsely flags FAC-13's lawful 85-98% winter peak campaign sitting directly on the facility's normal stoichiometric manifold. Clean-inlier low-load (&lt;76% load) covariance discrepancy confirms high-breakdown MLTS ({s3_core_gold:.3f}) versus OLS ({s3_core_ols:.3f}), IRLS+MCD ({s3_core_irls:.3f}), and unconditional MCD ({s3_core_raw:.3f}).
    </div>
  </section>

  <footer>
    Vlaamse Industriele Emissie- en Saneringsraad (VIESR) | Audit Basis: Memo VIESR-2026-M19, Enforcement Counsel Thread (2026-12-28 to 2027-01-04), Register VIESR-REG-2026-Q4 |
    All statutory threshold tests evaluated unrounded with inclusive &gt;= boundaries per Article 42. Companion files: viesr_2027_facility_compliance_register.csv and viesr_2027_compliance_audit_workbook.xlsx.
  </footer>
</div>
<script>
function filterRows(key, btn) {{
  document.querySelectorAll('.filters button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('#rosterTable tbody tr').forEach(tr => {{
    if (key === 'ALL') {{ tr.style.display = ''; }}
    else if (key === 'MCCO' || key === 'CLEARED') {{ tr.style.display = (tr.dataset.status === key) ? '' : 'none'; }}
    else {{ tr.style.display = (tr.dataset.cluster === key) ? '' : 'none'; }}
  }});
}}
let sortAsc = true;
function sortTable(col) {{
  const tbody = document.querySelector('#rosterTable tbody');
  const rows = Array.from(tbody.querySelectorAll('tr'));
  rows.sort((a, b) => {{
    const av = a.children[col].innerText.trim();
    const bv = b.children[col].innerText.trim();
    const an = parseFloat(av); const bn = parseFloat(bv);
    if (!isNaN(an) && !isNaN(bn)) return sortAsc ? an - bn : bn - an;
    return sortAsc ? av.localeCompare(bv) : bv.localeCompare(av);
  }});
  sortAsc = !sortAsc;
  rows.forEach(r => tbody.appendChild(r));
}}
</script>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(doc)
    return path


def _style_header(ws, row_idx, ncols, fill_hex="172B4D"):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    for c in range(1, ncols + 1):
        cell = ws.cell(row_idx, c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _autofit_cols(ws, min_w=11, max_w=42):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            val = cell.value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, min(max_w, len(s) + 3))
        ws.column_dimensions[col_letter].width = best


def _write_audit_workbook_xlsx(golden_dir, rows, diag):
    path = os.path.join(golden_dir, "viesr_2027_compliance_audit_workbook.xlsx")
    wb = openpyxl.Workbook()

    thin = Side(style="thin", color="D5DDE6")
    border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    breach_fill = PatternFill("solid", fgColor="FEF2F2")
    breach_font = Font(name="Calibri", size=10, bold=True, color="B91C1C")
    ok_fill = PatternFill("solid", fgColor="F0FDF4")
    ok_font = Font(name="Calibri", size=10, color="166534")
    title_font = Font(name="Calibri", size=14, bold=True, color="172B4D")
    sub_font = Font(name="Calibri", size=10, italic=True, color="42526E")
    body_font = Font(name="Calibri", size=10, color="1B2430")
    bold_font = Font(name="Calibri", size=10, bold=True, color="1B2430")

    # ------------------------------------------------------------------
    # Tab 1: Executive_Roster (Live formulas linking Tabs 2, 3, 4, 6)
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Executive_Roster"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "VIESR 2027 Mandatory Continuous Containment Order (MCCO) Certification Roster"
    ws1["A1"].font = title_font
    ws1["A2"] = "Closed-2026 Audit (Archive Close: 2026-12-31 23:59:59 CET; Governing Basis: Memo VIESR-2026-M19 & Register VIESR-REG-2026-Q4)"
    ws1["A2"].font = sub_font
    ws1["A3"] = CALL_SENTENCE
    ws1["A3"].font = Font(name="Calibri", size=11, bold=True, color="991B1B")
    ws1.merge_cells("A3:N3")
    ws1["A3"].alignment = Alignment(wrap_text=True, vertical="center")
    ws1.row_dimensions[3].height = 36

    headers1 = [
        "Facility ID", "Facility Name", "Cluster",
        "Gate 1 Events", "Gate 1 Cap", "Gate 1 Breach",
        "Gate 2 Uncont. %", "Gate 2 Cap %", "Gate 2 Breach",
        "Gate 3 Off-Regime %", "Gate 3 Cap %", "Gate 3 Breach",
        "Breached Gates Count", "2027 MCCO Order",
    ]
    ws1.append([])  # row 4 spacer
    ws1.append(headers1)  # row 5
    _style_header(ws1, 5, len(headers1))
    ws1.freeze_panes = "A6"

    for i, r in enumerate(rows):
        rr = 6 + i
        ws1.cell(rr, 1, f"=Corridor_Inputs!A{rr}")
        ws1.cell(rr, 2, f"=Corridor_Inputs!B{rr}")
        ws1.cell(rr, 3, f"=Corridor_Inputs!C{rr}")
        ws1.cell(rr, 4, f"=Perimeter_Plume_Linkage!D{rr}")
        ws1.cell(rr, 5, f"=Corridor_Inputs!G{rr}")
        ws1.cell(rr, 6, f'=IF(D{rr}>=E{rr},"YES","NO")')
        ws1.cell(rr, 7, f"=Yard_Catchment_Audit!F{rr}")
        ws1.cell(rr, 8, f"=Corridor_Inputs!H{rr}")
        ws1.cell(rr, 9, f'=IF(G{rr}>=H{rr},"YES","NO")')
        ws1.cell(rr, 10, f"=CEMS_Regime_Screening!E{rr}")
        ws1.cell(rr, 11, f"=Corridor_Inputs!I{rr}")
        ws1.cell(rr, 12, f'=IF(J{rr}>=K{rr},"YES","NO")')
        ws1.cell(rr, 13, f'=IF(F{rr}="YES",1,0)+IF(I{rr}="YES",1,0)+IF(L{rr}="YES",1,0)')
        ws1.cell(rr, 14, f'=IF(M{rr}>=1,"MCCO ORDER","CLEARED")')

        for col_i in range(1, 15):
            c = ws1.cell(rr, col_i)
            c.font = body_font
            c.border = border_cell
        ws1.cell(rr, 4).number_format = "0"
        ws1.cell(rr, 5).number_format = "0"
        ws1.cell(rr, 7).number_format = "0.00"
        ws1.cell(rr, 8).number_format = "0.0"
        ws1.cell(rr, 10).number_format = "0.00"
        ws1.cell(rr, 11).number_format = "0.0"
        ws1.cell(rr, 13).number_format = "0"

        if r["g1_breach"]:
            ws1.cell(rr, 4).fill = breach_fill
            ws1.cell(rr, 4).font = breach_font
            ws1.cell(rr, 6).fill = breach_fill
            ws1.cell(rr, 6).font = breach_font
        if r["g2_breach"]:
            ws1.cell(rr, 7).fill = breach_fill
            ws1.cell(rr, 7).font = breach_font
            ws1.cell(rr, 9).fill = breach_fill
            ws1.cell(rr, 9).font = breach_font
        if r["g3_breach"]:
            ws1.cell(rr, 10).fill = breach_fill
            ws1.cell(rr, 10).font = breach_font
            ws1.cell(rr, 12).fill = breach_fill
            ws1.cell(rr, 12).font = breach_font
        c_ord = ws1.cell(rr, 14)
        c_ord.fill = breach_fill if r["mcco_order"] else ok_fill
        c_ord.font = breach_font if r["mcco_order"] else ok_font
        c_ord.alignment = Alignment(horizontal="center")

    # Summary row 20
    ws1.cell(20, 1, "CORRIDOR TOTAL / BREACH COUNT").font = bold_font
    ws1.cell(20, 4, "=SUM(D6:D19)").number_format = "0"
    ws1.cell(20, 6, '=COUNTIF(F6:F19,"YES")').number_format = "0"
    ws1.cell(20, 7, "=AVERAGE(G6:G19)").number_format = "0.00"
    ws1.cell(20, 9, '=COUNTIF(I6:I19,"YES")').number_format = "0"
    ws1.cell(20, 10, "=AVERAGE(J6:J19)").number_format = "0.00"
    ws1.cell(20, 12, '=COUNTIF(L6:L19,"YES")').number_format = "0"
    ws1.cell(20, 13, "=SUM(M6:M19)").number_format = "0"
    ws1.cell(20, 14, '=COUNTIF(N6:N19,"MCCO ORDER")').number_format = "0"
    for col_i in range(1, 15):
        ws1.cell(20, col_i).font = bold_font
        ws1.cell(20, col_i).border = border_cell

    # ------------------------------------------------------------------
    # Tab 2: Perimeter_Plume_Linkage (Gate 1)
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Perimeter_Plume_Linkage")
    ws2["A1"] = "Gate 1: Ambient Perimeter Acute Vapor Attribution (2D Lagrangian Back-Trajectory)"
    ws2["A1"].font = title_font
    ws2["A2"] = "Unique corridor episodes (223 valid episodes; 294 station arrivals excluding 16 CAL_SPAN checks; 4-mast 10-min CET wind field)"
    ws2["A2"].font = sub_font
    ws2.append([])
    ws2.append([])
    h2 = [
        "Facility ID", "Facility Name", "Permit Class",
        "2D Back-Trajectory Events", "Statutory Cap1", "Margin (Events)",
        "Gate 1 Status", "Lag-0 Upwind (Refuted)", "Nearest Station (Refuted)",
        "Fixed -30m Lag (Refuted)",
    ]
    ws2.append(h2)
    _style_header(ws2, 5, len(h2))
    ws2.freeze_panes = "A6"

    s1 = diag["s1"]
    for i, r in enumerate(rows):
        rr = 6 + i
        fid = r["facility_id"]
        ws2.cell(rr, 1, fid)
        ws2.cell(rr, 2, r["facility_name"])
        ws2.cell(rr, 3, r["permit_class"])
        ws2.cell(rr, 4, int(round(s1["gold"][fid]))).number_format = "0"
        ws2.cell(rr, 5, f"=Corridor_Inputs!G{rr}").number_format = "0"
        ws2.cell(rr, 6, f"=D{rr}-E{rr}").number_format = "+0;-0;0"
        ws2.cell(rr, 7, f'=IF(D{rr}>=E{rr},"BREACH","COMPLIANT")')
        ws2.cell(rr, 8, int(round(s1["lag0"][fid]))).number_format = "0"
        ws2.cell(rr, 9, int(round(s1["near"][fid]))).number_format = "0"
        ws2.cell(rr, 10, int(round(s1["fix30"][fid]))).number_format = "0"
        for col_i in range(1, 11):
            ws2.cell(rr, col_i).font = body_font
            ws2.cell(rr, col_i).border = border_cell

    ws2.cell(20, 1, "TOTAL EPISODES").font = bold_font
    ws2.cell(20, 4, "=SUM(D6:D19)").number_format = "0"
    ws2.cell(20, 8, "=SUM(H6:H19)").number_format = "0"
    ws2.cell(20, 9, "=SUM(I6:I19)").number_format = "0"
    ws2.cell(20, 10, "=SUM(J6:J19)").number_format = "0"
    for col_i in range(1, 11):
        ws2.cell(20, col_i).font = bold_font
        ws2.cell(20, col_i).border = border_cell

    # Cross-record diagnostic block
    ws2["A22"] = "Corridor Physical Consistency Diagnostics"
    ws2["A22"].font = bold_font
    ws2.append(["Metric", "2D Back-Trajectory", "Lag-0 Straight-Line", "Fixed -30 min Lag"])
    _style_header(ws2, 23, 4, fill_hex="24476E")
    ws2.append(["Two-station sequential crossing disagreement (%)", round(100.0 * s1["pdis_gold"], 2), round(100.0 * s1["pdis_lag0"], 2), round(100.0 * s1["pdis_fix30"], 2)])
    ws2.append(["Documented maintenance turnaround conflict (%)", round(100.0 * s1["tconf_gold"], 2), round(100.0 * s1["tconf_lag0"], 2), "n/a"])

    chart1 = BarChart()
    chart1.title = "Gate 1: Attributed Acute Vapor Episodes vs Statutory Cap"
    chart1.y_axis.title = "Episodes / Year"
    data_ref1 = Reference(ws2, min_col=4, max_col=5, min_row=5, max_row=19)
    cats_ref1 = Reference(ws2, min_col=1, min_row=6, max_row=19)
    chart1.add_data(data_ref1, titles_from_data=True)
    chart1.set_categories(cats_ref1)
    chart1.width = 18
    chart1.height = 10
    ws2.add_chart(chart1, "L5")

    # ------------------------------------------------------------------
    # Tab 3: Yard_Catchment_Audit (Gate 2)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Yard_Catchment_Audit")
    ws3["A1"] = "Gate 2: Active Chemical-Handling Yard Stormwater Containment Audit"
    ws3["A1"].font = title_font
    ws3["A2"] = "Geodetic RTK/LiDAR elevation surface (8,844 points in m TAW), Priority-Flood depression overflow + D8 routing across 14 distinct active chemical zones"
    ws3["A2"].font = sub_font
    ws3.append([])
    ws3.append([])
    h3 = [
        "Facility ID", "Facility Name", "Parcel Area (m2)", "Active Chem Zone (m2)",
        "Runoff Coeff C", "Uncontained Chem Yard (%)", "Statutory Cap2 (%)",
        "Margin (pp)", "Gate 2 Status", "Voronoi Nearest (Refuted)",
        "Planar Slope (Refuted)", "Raw No-Fill D8 (Refuted)",
    ]
    ws3.append(h3)
    _style_header(ws3, 5, len(h3))
    ws3.freeze_panes = "A6"

    s2 = diag["s2"]
    yards = diag["world"]["yards"]
    for i, r in enumerate(rows):
        rr = 6 + i
        fid = r["facility_id"]
        yd = yards[fid]
        area_tot = yd["Lx"] * yd["Ly"]
        u0, u1 = yd["chem_box_u"]
        v0, v1 = yd["chem_box_v"]
        area_chem = area_tot * (u1 - u0) * (v1 - v0)
        ws3.cell(rr, 1, fid)
        ws3.cell(rr, 2, r["facility_name"])
        ws3.cell(rr, 3, round(area_tot, 1)).number_format = "#,##0.0"
        ws3.cell(rr, 4, round(area_chem, 1)).number_format = "#,##0.0"
        ws3.cell(rr, 5, round(yd["c_runoff"], 2)).number_format = "0.00"
        ws3.cell(rr, 6, round(s2["golden"][fid], 2)).number_format = "0.00"
        ws3.cell(rr, 7, f"=Corridor_Inputs!H{rr}").number_format = "0.0"
        ws3.cell(rr, 8, f"=F{rr}-G{rr}").number_format = "+0.00;-0.00;0.00"
        ws3.cell(rr, 9, f'=IF(F{rr}>=G{rr},"BREACH","COMPLIANT")')
        ws3.cell(rr, 10, round(s2["voronoi"][fid], 2)).number_format = "0.00"
        ws3.cell(rr, 11, round(s2["planar"][fid], 2)).number_format = "0.00"
        ws3.cell(rr, 12, round(s2["raw_d8_near"][fid], 2)).number_format = "0.00"
        for col_i in range(1, 13):
            ws3.cell(rr, col_i).font = body_font
            ws3.cell(rr, col_i).border = border_cell

    ws3.cell(20, 1, "MEAN / TOTAL").font = bold_font
    ws3.cell(20, 3, "=SUM(C6:C19)").number_format = "#,##0.0"
    ws3.cell(20, 4, "=SUM(D6:D19)").number_format = "#,##0.0"
    ws3.cell(20, 6, "=AVERAGE(F6:F19)").number_format = "0.00"
    ws3.cell(20, 10, "=AVERAGE(J6:J19)").number_format = "0.00"
    ws3.cell(20, 11, "=AVERAGE(K6:K19)").number_format = "0.00"
    ws3.cell(20, 12, "=AVERAGE(L6:L19)").number_format = "0.00"
    for col_i in range(1, 13):
        ws3.cell(20, col_i).font = bold_font
        ws3.cell(20, col_i).border = border_cell

    ws3["A22"] = "34-Storm Retention Sump Catchment Verification (476 Valid Storm Logs)"
    ws3["A22"].font = bold_font
    ws3.append(["Method", "Priority-Flood D8", "Voronoi Nearest", "Planar Slope", "Raw No-Fill D8"])
    _style_header(ws3, 23, 5, fill_hex="24476E")
    ws3.append([
        "Storm Sump Inflow Rel-RMSE (%)",
        round(100.0 * s2["sump_err"]["golden"], 2),
        round(100.0 * s2["sump_err"]["voronoi"], 2),
        round(100.0 * s2["sump_err"]["planar"], 2),
        round(100.0 * s2["sump_err"]["raw_d8_near"], 2),
    ])

    chart2 = BarChart()
    chart2.title = "Gate 2: Uncontained Active Chemical-Handling Yard (%) vs 15.0% Cap"
    chart2.y_axis.title = "Uncontained Share (%)"
    data_ref2 = Reference(ws3, min_col=6, max_col=7, min_row=5, max_row=19)
    cats_ref2 = Reference(ws3, min_col=1, min_row=6, max_row=19)
    chart2.add_data(data_ref2, titles_from_data=True)
    chart2.set_categories(cats_ref2)
    chart2.width = 18
    chart2.height = 10
    ws3.add_chart(chart2, "N5")

    # ------------------------------------------------------------------
    # Tab 4: CEMS_Regime_Screening (Gate 3)
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("CEMS_Regime_Screening")
    ws4["A1"] = "Gate 3: Continuous Multi-Analyte CEMS Operating Regime Screening (MLTS, h=0.65)"
    ws4["A1"].font = title_font
    ws4["A2"] = "5 EU IED analytes (SO2, NOx, CO, HCl, TOC in mg/Nm3) conditioned on shift steam_load_pct & 8-hr regional ambient temp; 99% chi2(df=5) = 15.086"
    ws4["A2"].font = sub_font
    ws4.append([])
    ws4.append([])
    h4 = [
        "Facility ID", "Facility Name", "Valid Shifts", "Mean Steam Load (%)",
        "MLTS Off-Regime (%)", "Statutory Cap3 (%)", "Margin (pp)", "Gate 3 Status",
        "OLS + Mah (Refuted)", "OLS + Fast-MCD (Refuted)",
        "IRLS + Fast-MCD (Refuted)", "Uncond. Fast-MCD (Refuted)",
    ]
    ws4.append(h4)
    _style_header(ws4, 5, len(h4))
    ws4.freeze_panes = "A6"

    s3 = diag["s3"]
    cems = diag["world"]["cems"]
    for i, r in enumerate(rows):
        rr = 6 + i
        fid = r["facility_id"]
        cd = cems[fid]
        ws4.cell(rr, 1, fid)
        ws4.cell(rr, 2, r["facility_name"])
        ws4.cell(rr, 3, int(len(cd["shift_days"]))).number_format = "#,##0"
        ws4.cell(rr, 4, round(float(np.mean(cd["load_pct"])), 2)).number_format = "0.00"
        ws4.cell(rr, 5, round(s3["golden"][fid], 2)).number_format = "0.00"
        ws4.cell(rr, 6, f"=Corridor_Inputs!I{rr}").number_format = "0.0"
        ws4.cell(rr, 7, f"=E{rr}-F{rr}").number_format = "+0.00;-0.00;0.00"
        ws4.cell(rr, 8, f'=IF(E{rr}>=F{rr},"BREACH","COMPLIANT")')
        ws4.cell(rr, 9, round(s3["ols_cls"][fid], 2)).number_format = "0.00"
        ws4.cell(rr, 10, round(s3["ols_mcd"][fid], 2)).number_format = "0.00"
        ws4.cell(rr, 11, round(s3["irls_mcd"][fid], 2)).number_format = "0.00"
        ws4.cell(rr, 12, round(s3["raw_mcd"][fid], 2)).number_format = "0.00"
        for col_i in range(1, 13):
            ws4.cell(rr, col_i).font = body_font
            ws4.cell(rr, col_i).border = border_cell

    ws4.cell(20, 1, "TOTAL SHIFTS / CORRIDOR MEAN").font = bold_font
    ws4.cell(20, 3, "=SUM(C6:C19)").number_format = "#,##0"
    ws4.cell(20, 4, "=AVERAGE(D6:D19)").number_format = "0.00"
    ws4.cell(20, 5, "=AVERAGE(E6:E19)").number_format = "0.00"
    ws4.cell(20, 9, "=AVERAGE(I6:I19)").number_format = "0.00"
    ws4.cell(20, 10, "=AVERAGE(J6:J19)").number_format = "0.00"
    ws4.cell(20, 11, "=AVERAGE(K6:K19)").number_format = "0.00"
    ws4.cell(20, 12, "=AVERAGE(L6:L19)").number_format = "0.00"
    for col_i in range(1, 13):
        ws4.cell(20, col_i).font = bold_font
        ws4.cell(20, col_i).border = border_cell

    ws4["A22"] = "Clean Low-Load (<76% Steam Load) Stoichiometric Core Discrepancy"
    ws4["A22"].font = bold_font
    ws4.append(["Estimator", "High-Breakdown MLTS", "OLS + Classical Mah", "OLS + Fast-MCD", "IRLS + Fast-MCD", "Uncond. Fast-MCD"])
    _style_header(ws4, 23, 6, fill_hex="24476E")
    ws4.append([
        "Low-load core covariance discrepancy",
        round(s3["fals_err"]["golden"], 4),
        round(s3["fals_err"]["ols_cls"], 4),
        round(s3["fals_err"]["ols_mcd"], 4),
        round(s3["fals_err"]["irls_mcd"], 4),
        round(s3["fals_err"]["raw_mcd"], 4),
    ])

    chart3 = BarChart()
    chart3.title = "Gate 3: Off-Regime CEMS Shift Share (%) vs 10.0% Cap"
    chart3.y_axis.title = "Off-Regime Shifts (%)"
    data_ref3 = Reference(ws4, min_col=5, max_col=6, min_row=5, max_row=19)
    cats_ref3 = Reference(ws4, min_col=1, min_row=6, max_row=19)
    chart3.add_data(data_ref3, titles_from_data=True)
    chart3.set_categories(cats_ref3)
    chart3.width = 18
    chart3.height = 10
    ws4.add_chart(chart3, "N5")

    # ------------------------------------------------------------------
    # Tab 5: Alternative_Estimates (Defensible Method Convergence vs Shortcuts)
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Alternative_Estimates")
    ws5["A1"] = "Defensible Methodological Variants and Refuted Alternative Approaches"
    ws5["A1"].font = title_font
    ws5["A2"] = "Every defensible implementation within each statutory pathway certifies the identical six-facility 2027 MCCO roster"
    ws5["A2"].font = sub_font
    ws5.append([])
    ws5.append([])
    h5 = ["Pathway", "Route / Method Class", "Classification", "Key Breaching / Guard Figures", "Resulting MCCO Verdict"]
    ws5.append(h5)
    _style_header(ws5, 5, len(h5))
    ws5.freeze_panes = "A6"

    f1_02 = [int(round(x)) for x in s1["families"]["FAC-02"]]
    f1_09 = [int(round(x)) for x in s1["families"]["FAC-09"]]
    f1_11 = [int(round(x)) for x in s1["families"]["FAC-11"]]
    f2_04 = [round(x, 2) for x in s2["families"]["FAC-04"]]
    f2_10 = [round(x, 2) for x in s2["families"]["FAC-10"]]
    f2_06 = [round(x, 2) for x in s2["families"]["FAC-06"]]
    f3_01 = [round(x, 2) for x in s3["families"]["FAC-01"]]
    f3_07 = [round(x, 2) for x in s3["families"]["FAC-07"]]
    f3_13 = [round(x, 2) for x in s3["families"]["FAC-13"]]

    alt_rows = [
        ("Gate 1", "2D Back-Trajectory Family (Euler/RK2/RK4/Petterssen; IDW/Barnes)", "Valid Defensible",
         f"FAC-02: {min(f1_02)}-{max(f1_02)}, FAC-09: {min(f1_09)}-{max(f1_09)}, FAC-11: {min(f1_11)}-{max(f1_11)}", "Identical MCCO Roster"),
        ("Gate 1", "Arrival-Time Lag-0 Straight-Line Upwind", "Refuted Shortcut",
         f"FAC-02: {int(round(s1['lag0']['FAC-02']))}, FAC-09: {int(round(s1['lag0']['FAC-09']))}, FAC-11: {int(round(s1['lag0']['FAC-11']))} ({100*s1['pdis_lag0']:.1f}% pair conflict)", "Wrong Roster (Drops FAC-02/09, Flags FAC-11)"),
        ("Gate 1", "Fixed -30 min Lag Straight-Line Wind", "Refuted Shortcut",
         f"FAC-02: {int(round(s1['fix30']['FAC-02']))}, FAC-09: {int(round(s1['fix30']['FAC-09']))}, FAC-11: {int(round(s1['fix30']['FAC-11']))} ({100*s1['pdis_fix30']:.1f}% pair conflict)", "Wrong Roster (Drops FAC-02/09, Flags FAC-11)"),
        ("Gate 2", "Conditioned Hydrological Routing Family (TIN/Cubic/RBF/IDW; Priority-Flood/Planchon-Darboux/Breach; D8/D4/MFD)", "Valid Defensible",
         f"FAC-04: {min(f2_04):.2f}-{max(f2_04):.2f}%, FAC-10: {min(f2_10):.2f}-{max(f2_10):.2f}%, FAC-06: {min(f2_06):.2f}-{max(f2_06):.2f}%", "Identical MCCO Roster"),
        ("Gate 2", "Euclidean Nearest-Drain Voronoi / Planar Yard Slope", "Refuted Shortcut",
         f"FAC-04: {s2['voronoi']['FAC-04']:.2f}%, FAC-10: {s2['voronoi']['FAC-10']:.2f}%, FAC-06: {s2['voronoi']['FAC-06']:.2f}% ({100*s2['sump_err']['voronoi']:.1f}% sump Rel-RMSE)", "Wrong Roster (Drops FAC-04/10, Flags FAC-06)"),
        ("Gate 2", "Raw Unconditioned D8 (No Depression Overflow)", "Refuted Shortcut",
         f"FAC-04: {s2['raw_d8_near']['FAC-04']:.2f}%, FAC-10: {s2['raw_d8_near']['FAC-10']:.2f}%, FAC-06: {s2['raw_d8_near']['FAC-06']:.2f}% ({100*s2['sump_err']['raw_d8_near']:.1f}% sump Rel-RMSE)", "Wrong Roster (Traps Puddles, Flags FAC-06)"),
        ("Gate 3", "High-Breakdown Multivariate Regression Family (MLTS h=0.55-0.75, Joint-MCD, Multivariate S & MM)", "Valid Defensible",
         f"FAC-01: {min(f3_01):.2f}-{max(f3_01):.2f}%, FAC-07: {min(f3_07):.2f}-{max(f3_07):.2f}%, FAC-13: {min(f3_13):.2f}-{max(f3_13):.2f}%", "Identical MCCO Roster"),
        ("Gate 3", "OLS + Classical Mahalanobis / OLS + Fast-MCD", "Refuted Shortcut",
         f"FAC-01: {s3['ols_cls']['FAC-01']:.2f}-{s3['ols_mcd']['FAC-01']:.2f}%, FAC-07: {s3['ols_cls']['FAC-07']:.2f}-{s3['ols_mcd']['FAC-07']:.2f}% (masked)", "Wrong Roster (Drops FAC-01 & FAC-07)"),
        ("Gate 3", "Coordinate-Wise Tukey-Biweight IRLS + Fast-MCD", "Refuted Shortcut",
         f"FAC-01: {s3['irls_mcd']['FAC-01']:.2f}%, FAC-07: {s3['irls_mcd']['FAC-07']:.2f}%, FAC-13: {s3['irls_mcd']['FAC-13']:.2f}%", "Wrong Roster (Drops FAC-01 & FAC-07)"),
        ("Gate 3", "Unconditional Fast-MCD / Joint 2-Component GMM", "Refuted Shortcut",
         f"FAC-13: {s3['raw_mcd']['FAC-13']:.2f}% (Uncond. MCD) / {s3['gmm2_joint']['FAC-13']:.2f}% (Joint GMM2) false positive", "Wrong Roster (Falsely Flags FAC-13)"),
    ]
    for idx, ar in enumerate(alt_rows):
        rr = 6 + idx
        for ci, val in enumerate(ar, 1):
            c = ws5.cell(rr, ci, val)
            c.font = bold_font if ar[2] == "Valid Defensible" and ci == 3 else body_font
            c.border = border_cell
            if ar[2] == "Valid Defensible" and ci == 3:
                c.fill = ok_fill
                c.font = ok_font
            elif ar[2] != "Valid Defensible" and ci == 3:
                c.fill = breach_fill
                c.font = breach_font

    # ------------------------------------------------------------------
    # Tab 6: Corridor_Inputs (Source Permit Register & Archive Notes)
    # ------------------------------------------------------------------
    ws6 = wb.create_sheet("Corridor_Inputs")
    ws6["A1"] = "VIESR Facility Permit Register Parameters and Archive Controls (VIESR-REG-2026-Q4)"
    ws6["A1"].font = title_font
    ws6["A2"] = "Authoritative statutory ceilings, Lambert-72 coordinates, and turnaround spans from viesr_facility_permit_register.html"
    ws6["A2"].font = sub_font
    ws6.append([])
    ws6.append([])
    h6 = [
        "Facility ID", "Facility Name", "Cluster", "Lambert72 X (km)", "Lambert72 Y (km)",
        "Permit Class", "Cap1 (Events/yr)", "Cap2 (Uncont. %)", "Cap3 (Off-Regime %)",
        "Turnaround Days",
    ]
    ws6.append(h6)
    _style_header(ws6, 5, len(h6))
    ws6.freeze_panes = "A6"

    for i, f in enumerate(core.FACILITIES):
        rr = 6 + i
        ws6.cell(rr, 1, f[0])
        ws6.cell(rr, 2, f[1])
        ws6.cell(rr, 3, f[2])
        ws6.cell(rr, 4, f[3]).number_format = "0.000"
        ws6.cell(rr, 5, f[4]).number_format = "0.000"
        ws6.cell(rr, 6, rows[i]["permit_class"])
        ws6.cell(rr, 7, int(f[5])).number_format = "0"
        ws6.cell(rr, 8, float(f[6])).number_format = "0.0"
        ws6.cell(rr, 9, float(f[7])).number_format = "0.0"
        ws6.cell(rr, 10, int(f[9])).number_format = "0"
        for col_i in range(1, 11):
            ws6.cell(rr, col_i).font = body_font
            ws6.cell(rr, col_i).border = border_cell

    for ws in (ws1, ws2, ws3, ws4, ws5, ws6):
        _autofit_cols(ws)

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Bram Vermeulen",
        last_by="Bram Vermeulen",
        created="2027-01-06T10:15:40Z",
        modified="2027-01-08T11:32:14Z",
        title="VIESR 2027 Corridor Compliance Audit Workbook",
        excel=True,
        company="Vlaamse Industriele Emissie- en Saneringsraad",
    )
    return path


def build_goldens(diag, golden_dir=None):
    if golden_dir is None:
        golden_dir = os.path.join(TASK_DIR, "golden")
    os.makedirs(golden_dir, exist_ok=True)
    for fn in os.listdir(golden_dir):
        fp = os.path.join(golden_dir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    rows = _facility_rows(diag)
    _write_register_csv(golden_dir, rows)
    _write_dossier_html(golden_dir, rows, diag)
    _write_audit_workbook_xlsx(golden_dir, rows, diag)

    # Distinct mtimes strictly after as_of (2027-01-05)
    stamps = {
        "viesr_2027_facility_compliance_register.csv": _utc_dt("2027-01-06T14:22:10Z"),
        "viesr_2027_containment_order_dossier.html":   _utc_dt("2027-01-07T16:48:33Z"),
    }
    postprocess.own_mtimes(golden_dir, stamps)
    return rows


if __name__ == "__main__":
    spec, diag = core.build_spec(core.PRIMARY_SEED, verbose=False)
    build_goldens(diag)
    print("Built golden deliverables in dr_task2/golden/")
