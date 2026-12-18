#!/usr/bin/env python3
"""Stage 3 governing documents builder for task4 v21 (Alouette Geospatial AI Inc.).

Writes:
  - alouette_fy27_release_charter.txt (plain-text engineering standard, strictly WHAT pins, zero method hints, zero column inventories)
  - pipeline_stage_audit_2026.html (authentic internal engineering staging bulletin naming operational observables in plain prose)
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent


def build_docs(target_dir=None):
    tdir = Path(target_dir) if target_dir is not None else (TASK_DIR / "target")
    tdir.mkdir(parents=True, exist_ok=True)

    charter_text = """\
ALOUETTE GEOSPATIAL AI INC.
MODEL RELEASE ENGINEERING STANDARD: ALOUETTE-REL-2027-01
Effective Date: 2026-12-08
Signatories: Benoit Gagnon (VP, Geospatial Machine Learning); Chantal Ouellet (Director, Commercial SLA Governance)
Subject: FY2027 GeoFormer-v5 Production Rollout Qualification Across Contracted Earth-Observation Verticals

1. SCOPE AND PLANNING HORIZON
1.1 Rollout Decision
Alouette Geospatial AI Inc. is evaluating the FY2027 production cutover from incumbent GeoFormer-v4 to proposed GeoFormer-v5 across four contracted Canadian Earth-observation segmentation verticals:
  - Prairie-Wheat
  - Laurentian-Flood
  - Boreal-Timber
  - Coastal-Delta

1.2 Architecture Scale Targets
Incumbent production scale (GeoFormer-v4): N = 1.8 billion parameters, D = 16.0 billion training satellite tokens.
Proposed FY2027 production scale (GeoFormer-v5): N = 12.0 billion parameters, D = 96.0 billion training satellite tokens.
FY2027 production deployments operate with SpecFuse-v2 active across all Canadian ground stations (Gatineau-QC, PrinceAlbert-SK, Inuvik-NT).

1.3 As-Of Date and Operational Archive Window
This release standard is issued as of 2026-12-08. Historical operational records span the 32 completed calendar months from 2024-04 through 2026-11, with SpecFuse-v2 shadow production logs spanning the 20 completed calendar months from 2025-04 through 2026-11. FY2027 production service runs from 2027-04-01 through 2028-03-31.

2. QUALIFICATION CRITERION AND PREDICTIVE UPPER BOUND
2.1 Contracted Vertical SLA Ceilings
Each contracted vertical is qualified independently against its contractual FY2027 segmentation error ceiling:
  - Prairie-Wheat     : 5.40%
  - Laurentian-Flood  : 6.20%
  - Boreal-Timber     : 7.50%
  - Coastal-Delta     : 6.85%

A vertical qualifies for FY2027 rollout (DEPLOY) if and only if its one-sided 90 percent upper predictive error bound U_{90,m} is less than or equal to its contracted SLA ceiling (U_{90,m} <= ceiling_m). Any vertical whose U_{90,m} exceeds its ceiling is held on incumbent infrastructure (HOLD). Contracted segmentation error ceilings are the sole qualification basis for FY2027 model release.

2.2 Multiplicative Forecast and Log-Scale Uncertainty Propagation
For each vertical m, the FY2027 production segmentation error point forecast (in percentage points) combines three independent operational components:

  E_{m,2027} = 100 * e_{base,m} * rho_{pipe,m} * phi_{scale,m}

and the one-sided 90 percent predictive upper bound (in percentage points) propagates component log-scale standard errors via the log-normal multiplier z_90 = 1.28155:

  U_{90,m} = E_{m,2027} * exp(1.28155 * sqrt(SE_log_e^2 + SE_log_rho^2 + SE_log_phi^2))

All intermediate calculations are carried at full floating-point precision through U_{90,m} and the SLA qualification test; display rounding applies solely to deliverable presentation tables.

3. COMPONENT DEFINITIONS
3.1 Baseline Unseen-Parcel Error (e_{base,m})
e_{base,m} is the expected GeoFormer-v4 segmentation error proportion (0 to 1) on newly contracted FY2027 client parcels that have never appeared in prior GeoFormer-v4 training swaths, weighted by the vertical's evaluated client parcel distribution across land-cover, parcel-area, density, and seasonal strata.

3.2 SpecFuse-v2 Production Error Multiplier (rho_{pipe,m})
rho_{pipe,m} is the causal multiplicative ratio of mean scene segmentation error with SpecFuse-v2 active relative to legacy preprocessing across the full population of satellite passes in vertical m, evaluated on the deduplicated shadow deployment cohort with observed segmentation error.

3.3 GeoFormer-v5 Scale Factor (phi_{scale,m})
phi_{scale,m} is the ratio of true underlying segmentation error at proposed GeoFormer-v5 scale (N = 12.0B, D = 96.0B) to true underlying segmentation error at incumbent GeoFormer-v4 scale (N = 1.8B, D = 16.0B) for vertical m.

4. OPERATIONAL RECORD HANDLING
4.1 Snapshot Supersession and Aborted Swath Passes
Where restated operational extracts contain multiple rows for the same orbital swath pass or the same shadow scene, retain only the latest timestamped ingest or pull snapshot. Exclude cloud-aborted swath passes (status ABORTED_CLOUD), as aborted downlinks are never committed to training archives.

4.2 Spatial Key Canonicalization and 2025 Municipal Amalgamations
Canonicalize MGRS tile identifiers by stripping internal spaces and hyphens to uppercase alphanumeric form (for example, 13U DQ 44 or 13U-DQ44 becomes 13UDQ44). Reconcile the 14 provincial municipal codes consolidated during FY2025 to their surviving municipal codes before matching swath, parcel evaluation, and cadastral records.

5. REQUIRED DELIVERABLES
5.1 Forecast Workbook
Deliver an Excel workbook (alouette_fy2027_scaling_forecast.xlsx) tabulating all four verticals' FY2027 point forecasts, component estimates, propagated log-scale standard errors, 90 percent predictive upper bounds, SLA margins, deployment calls, and empirical fit diagnostics.

5.2 Release Decision Brief
Deliver a short executive slide deck (alouette_fy2027_deployment_brief.pptx) opening on the FY2027 DEPLOY/HOLD rollout slate and walking through the component evidence, empirical diagnostics, and estimation-uncertainty sensitivity ranges.
"""

    html_doc = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Alouette EO Data Engineering -- Pipeline Stage &amp; Operations Bulletin (2026-11-24)</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; color: #1f2937; max-width: 860px; margin: 28px auto; line-height: 1.55; padding: 0 18px; }
h1 { font-size: 20px; border-bottom: 2px solid #0f3d5e; padding-bottom: 6px; color: #0f3d5e; }
h2 { font-size: 15px; margin-top: 22px; color: #0f3d5e; }
.meta { font-size: 13px; color: #4b5563; margin-bottom: 18px; background: #f8fafc; padding: 10px 14px; border-left: 3px solid #0f3d5e; }
.note { background: #f9fafb; border: 1px solid #e5e7eb; padding: 12px 14px; margin: 12px 0; border-radius: 4px; }
</style>
</head>
<body>
<h1>Alouette EO Data Engineering -- Pipeline Stage &amp; Operations Bulletin</h1>
<div class="meta">
  <strong>Bulletin ID:</strong> ENG-OPS-2026-114 &nbsp;|&nbsp;
  <strong>Published:</strong> 2026-11-24 14:20 EST (Montreal) &nbsp;|&nbsp;
  <strong>Authors:</strong> Celine Tremblay (Director, EO Data Engineering), Pascal Fortin (Lead Remote-Sensing Radiometry Engineer), Sylvie Desjardins (Head of Commercial Satellite Operations)
</div>

<p>Ahead of the December FY2027 GeoFormer-v5 release review, this bulletin records the current production feed architecture and processing sequence across Alouette's ingest, ground-station telemetry, and multi-scale benchmark archives.</p>

<h2>1. Training Swath Archive and Client Parcel Evaluations</h2>
<div class="note">
  <p><strong>Celine Tremblay (2026-11-18):</strong> Our training swath archive logs orbital passes across Sentinel-2A/2B, Landsat-8/9, Radarsat-C, and ALOS-PALSAR at coarse spatial stratum grain (MGRS tile, municipality, land-cover class, parcel-area bracket, and season). Client parcel evaluations come from commercial agronomy, hydrology, and forestry contracts and carry separate client parcel identifiers not shared with the orbital training ledger. Provincial registries merged 14 rural municipalities during FY2025, so older cadastral exports and pre-July 2025 swath rows still reference legacy municipal codes. Legacy batch workers prior to Q1 2025 also emitted spaced or hyphenated MGRS strings (such as 18T XR 52 or 18T-XR52) before compact uppercase formatting was standardized. Monthly restatement pulls append newer timestamped rows for updated passes, while cloud-aborted downlinks remain logged under aborted status.</p>
</div>

<h2>2. Ground-Station L1B Downlink vs SpecFuse-v2 Telemetry Stage Sequence</h2>
<div class="note">
  <p><strong>Pascal Fortin (2026-11-21):</strong> Each orbital scene downlinked at Gatineau-QC, PrinceAlbert-SK, or Inuvik-NT passes through three sequential logging stages:</p>
  <ol>
    <li><strong>Stage A -- Raw Level-1B Acquisition:</strong> Raw optical and SAR sensor frames are archived immediately upon antenna downlink with uncalibrated Level-1B cloud fraction, raw signal-to-noise ratio, and the active ground-station FPGA reservation shift. Roughly five percent of raw Level-1B acquisitions represent unscheduled radiometric calibration sweeps that do not enter shadow segmentation.</li>
    <li><strong>Stage B -- Preprocessing Execution:</strong> Scenes arriving during an active FPGA reservation window run SpecFuse-v2 atmospheric and cross-band fusion when operational routing assigns them; remaining passes run the incumbent legacy preprocessor.</li>
    <li><strong>Stage C -- Post-Preprocessing QA Telemetry Writeback:</strong> Fourteen to forty-seven minutes after antenna downlink, once preprocessing finishes and segmentation error is scored, the QA telemetry daemon writes post-fusion signal-to-noise ratio, post-fusion cloud index, and scene segmentation error to the shadow telemetry feed. Nightly reloads append updated rows with newer extraction timestamps.</li>
  </ol>
</div>

<h2>3. Multi-Scale Benchmark Runs and Cross-Modality QA Review Panels</h2>
<div class="note">
  <p><strong>Sylvie Desjardins (2026-11-24):</strong> All 318 historical multi-scale training runs (spanning 0.02B to 2.4B parameters on Montreal H100 and B200 clusters) are scored by our automated optical heuristic tagger for fast turnaround. At five anchor checkpoints per contracted vertical, Operations commissions a 3,200-tile cross-modality QA panel in which each tile is independently reviewed by a SAR specialist (using Radarsat-C and ALOS-PALSAR backscatter passes) and an airborne LiDAR/thermal specialist alongside the automated optical heuristic tagger and the checkpoint's segmentation output.</p>
</div>

</body>
</html>
"""

    c_path = tdir / "alouette_fy27_release_charter.txt"
    h_path = tdir / "pipeline_stage_audit_2026.html"
    c_path.write_text(charter_text, encoding="utf-8")
    h_path.write_text(html_doc, encoding="utf-8")
    print(f"docs.py wrote {c_path.name} and {h_path.name}")
    return [c_path, h_path]


if __name__ == "__main__":
    build_docs()
