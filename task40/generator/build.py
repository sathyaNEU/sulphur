#!/usr/bin/env python3
"""task40/generator/build.py -- Unified Vervain Collaborative Cloud operational pack & golden builder.

Builds Vervain Workspace's unified multi-department enterprise archive (shared workspace entity graph
across rollout history, metered billing, seat amendments, onboarding audits, and SSO telemetry) and
golden deliverables directly from core.simulate_vervain_platform(). Supports `--out <dir>` for
byte-identical rebuild verification.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import shutil
import sys

import numpy as np
import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Vervain Collaborative Cloud Inc."
AS_OF = "2026-12-31"
DIALS = core.DIALS
DIAL_Q = core.DIAL_Q
PILOT_CODES = {"Dial-160": "Pilot-160", "Dial-240": "Pilot-240", "Dial-320": "Pilot-320", "Dial-400": "Pilot-400"}
PILOT_TO_DIAL = {v: k for k, v in PILOT_CODES.items()}
PILOT_Q_TO_DIAL = {int(q): k for k, q in DIAL_Q.items()}
N_TARGET = core.N_TARGET
F_PACK_MONTHLY = core.F_PACK_MONTHLY
ARPA_BASE = core.ARPA_BASE
C_FREE = core.C_FREE
Q_ENG_2027 = core.Q_ENG_2027
FX_CAD_PER_USD = 1.36
USD_LIST_RATES = {0.25: 0.18, 0.45: 0.33, 0.70: 0.51, 0.95: 0.70}

PROVINCES = ("ON", "QC", "BC", "AB", "NS", "MB", "SK")
PROVINCE_W = (0.39, 0.21, 0.16, 0.12, 0.05, 0.04, 0.03)
METRO_TAGS = {
    "ON": ("tor", "ott", "wat", "ham"),
    "QC": ("mtl", "qbc", "lav"),
    "BC": ("van", "vic", "kel"),
    "AB": ("cal", "edm"),
    "NS": ("hfx",),
    "MB": ("wpg",),
    "SK": ("sas", "reg"),
}
INDUSTRIES = (
    "Financial Services",
    "Logistics and Freight",
    "Retail and Commerce",
    "Industrial Manufacturing",
    "Telecommunications",
    "Professional Services",
    "Utilities and Grid Ops",
)
INDUSTRY_W = (0.21, 0.16, 0.15, 0.14, 0.11, 0.13, 0.10)
CRM_PLATFORMS = ("Salesforce Enterprise", "HubSpot Operations", "Dynamics 365", "Zendesk Suite")
CRM_W = (0.44, 0.26, 0.18, 0.12)
CI_PROVIDERS = ("GitHub Actions", "GitLab CI", "Buildkite", "CircleCI")
CI_W = (0.47, 0.29, 0.13, 0.11)
COMPANY_TIERS = ("Mid-Market", "Enterprise", "Strategic")
TIER_W = (0.46, 0.38, 0.16)
TIER_TAG = {"Mid-Market": "mid", "Enterprise": "ent", "Strategic": "str"}
IDP_VENDORS = ("Okta Workforce", "Microsoft Entra ID", "Ping Identity", "OneLogin")
IDP_W = (0.42, 0.37, 0.13, 0.08)
POP_CITIES = ("yyz-01", "yul-02", "yvr-01", "yyc-01")


def _det_ids(prefix_rng, n, provinces, company_tiers, tag_salt):
    """Generate unique, realistic Canadian workspace IDs whose tier segment matches company_tier."""
    out = []
    seen = set()
    for i in range(n):
        prov = provinces[i]
        metro = METRO_TAGS[prov][int(prefix_rng.integers(0, len(METRO_TAGS[prov])))]
        ttag = TIER_TAG[str(company_tiers[i])]
        k = 0
        while True:
            h = hashlib.blake2b(f"{tag_salt}:{i}:{k}".encode(), digest_size=4).hexdigest()[:6]
            cand = f"{metro}-{ttag}-{h}"
            if cand not in seen:
                seen.add(cand)
                out.append(cand)
                break
            k += 1
    return out


def _iso_utc(y, m, d, H, M, S):
    return dt.datetime(y, m, d, H, M, S, tzinfo=dt.timezone.utc)


def _fmt_z(t):
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _pdf_styles():
    s = {}
    s["title"] = ParagraphStyle(
        "Title", fontName="Helvetica-Bold", fontSize=15.5, leading=19,
        textColor=colors.HexColor("#1B365D"), spaceAfter=4, alignment=TA_LEFT,
    )
    s["sub"] = ParagraphStyle(
        "Sub", fontName="Helvetica", fontSize=9.2, leading=12.5,
        textColor=colors.HexColor("#4A5568"), spaceAfter=10,
    )
    s["h1"] = ParagraphStyle(
        "H1", fontName="Helvetica-Bold", fontSize=11.2, leading=14.5,
        textColor=colors.HexColor("#1B365D"), spaceBefore=10, spaceAfter=4,
    )
    s["body"] = ParagraphStyle(
        "Body", fontName="Helvetica", fontSize=9.3, leading=13.2,
        textColor=colors.HexColor("#1A202C"), spaceAfter=6,
    )
    s["small"] = ParagraphStyle(
        "Small", fontName="Helvetica-Oblique", fontSize=8.3, leading=11.0,
        textColor=colors.HexColor("#4A5568"), spaceAfter=4,
    )
    s["th"] = ParagraphStyle(
        "TH", fontName="Helvetica-Bold", fontSize=8.5, leading=10.5,
        textColor=colors.HexColor("#1B365D"),
    )
    s["td"] = ParagraphStyle(
        "TD", fontName="Helvetica", fontSize=8.5, leading=10.5,
        textColor=colors.HexColor("#1A202C"),
    )
    s["tdr"] = ParagraphStyle(
        "TDR", fontName="Helvetica", fontSize=8.5, leading=10.5,
        textColor=colors.HexColor("#1A202C"), alignment=TA_RIGHT,
    )
    return s


def _make_table(rows, col_widths, st):
    data = []
    for r_idx, row in enumerate(rows):
        styled = []
        for c_idx, val in enumerate(row):
            if r_idx == 0:
                styled.append(Paragraph(f"<b>{val}</b>", st["th"]))
            else:
                align = st["tdr"] if (c_idx > 0 and any(ch.isdigit() for ch in str(val)) and len(str(val)) < 24) else st["td"]
                styled.append(Paragraph(str(val), align))
        data.append(styled)
    return Table(data, colWidths=col_widths)


def write_commercial_brief_pdf(path):
    """Target File 1: Commercial rollout brief pinning WHAT definitions and Finance/RevOps conventions (zero contest/method hints)."""
    st = _pdf_styles()
    story = [
        Paragraph("FY2027 Canvas Automate Commercial Rollout Brief", st["title"]),
        Paragraph(
            "Reference: VCC-COM-2027-04  |  Owner: Wesley Lang, VP Product Pricing  |  "
            "Launch Date: 1 January 2027  |  Snapshot: 31 December 2026  |  Reporting Currency: CAD",
            st["sub"],
        ),
        Paragraph("Commercial Decision Scope and Candidate Tiers", st["h1"]),
        Paragraph(
            "Vervain Collaborative Cloud Inc. is launching Canvas Automate across its Canadian multi-department "
            "enterprise base on 1 January 2027. Prior to billing-system setup, the Product Pricing and Rollout "
            "Committee will select one Product Ops monthly free-tier allowance package from four candidates: "
            "Dial-160 (160 monthly runs), Dial-240 (240 monthly runs), Dial-320 (320 monthly runs), and Dial-400 "
            "(400 monthly runs). Commercial policy selects the single candidate maximizing forecasted FY2027 net "
            "incremental recurring margin V(q), expressed in millions of Canadian dollars (CAD M), over the "
            "12-month FY2027 accrual year from 1 January 2027 through 31 December 2027.",
            st["body"],
        ),
        Paragraph("Eligible Enterprise Population and Departmental Scope", st["h1"]),
        Paragraph(
            "Commercial rollout economics cover the exact target population of 10,000 eligible multi-department "
            "enterprise workspaces on the FY2027 eligibility roster (N = 10,000). A workspace counts as an active "
            "dual-team adopter only when both its Product Ops team and its Data Engineering team are active on "
            "Canvas Automate. During 2024 through 2026, legacy enterprise rollouts enforced one shared monthly "
            "run allowance identically across both departments. In FY2027, Data Engineering receives a dedicated "
            "enterprise CI allowance fixed at 600 monthly runs across every candidate tier, while the chosen "
            "allowance package q governs Product Ops exclusively.",
            st["body"],
        ),
        Paragraph("Unlimited Automation Pack Conversion and Base Revenue Basis", st["h1"]),
        Paragraph(
            "Active dual-team adopting workspaces may upgrade to the FY2027 Unlimited Automation Pack at a flat "
            "subscription fee of CAD 150 per month (CAD 1,800 base annual recurring revenue per paid account "
            "before contract seat adjustments). Legacy per-run overage billing is retired for FY2027 Canvas "
            "Automate subscribers. Under Vervain's commercial demand convention, an active adopting workspace "
            "upgrades to the flat monthly pack if and only if its monthly willingness-to-pay consumer surplus on "
            "additional automation runs above its free-tier allowance q exceeds the CAD 150 monthly fee under the "
            "workspace's downward-sloping linear monthly demand schedule for automation runs.",
            st["body"],
        ),
        Paragraph("Paid-Year Billed-Seat Expansion and Free-Tier Serving Cost", st["h1"]),
        Paragraph(
            "Upgraded accounts expand or contract contracted seat packs over their first paid year as team "
            "utilization moves from each tier's post-upgrade onboarding utilization position. Because subscription "
            "revenue accrues monthly across the 12-month paid year, the paid-year billed-seat expansion multiplier "
            "M_exp(q) is defined as the expected 12-month time-averaged billed-seat ratio over months 0 through 12 "
            "relative to initial seats at upgrade, rather than a single end-of-month-12 spot figure. Free-tier "
            "cloud-runner serving cost scales linearly with the Product Ops monthly allowance at CAD 0.40 per "
            "free monthly run per active dual-team adopting workspace-year (C_free(q) = 0.40 * q).",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Commercial Margin Identity and Tier Rate Card", st["h1"]),
            Paragraph(
                "For each candidate Product Ops allowance tier q in {160, 240, 320, 400}, forecasted FY2027 net "
                "incremental recurring margin in CAD millions equals: "
                "V(q) = A_2027(q) * [p_pay(q) * 1,800 * M_exp(q) - 0.40 * q] / 1,000,000, where A_2027(q) is "
                "forecasted active dual-team adopting workspaces out of 10,000, p_pay(q) is the paid Unlimited "
                "Automation Pack upgrade conversion rate, and M_exp(q) is the 12-month revenue-accrual billed-seat "
                "expansion multiplier.",
                st["body"],
            ),
            _make_table(
                [
                    ["Candidate Tier", "Product Ops Cap (runs/mo)", "Data Eng Cap (runs/mo)", "Pack Fee (CAD/mo)", "Free Compute (CAD/adopter-yr)"],
                    ["Dial-160", "160", "600", "150.00", "64.00"],
                    ["Dial-240", "240", "600", "150.00", "96.00"],
                    ["Dial-320", "320", "600", "150.00", "128.00"],
                    ["Dial-400", "400", "600", "150.00", "160.00"],
                ],
                [90, 95, 95, 85, 115],
                st,
            ),
        ]),
        Spacer(1, 6),
        Paragraph("Billing Schedule and Revenue-Operations Accounting Conventions", st["h1"]),
        Paragraph(
            "Legacy metered contracts in the enterprise rate-card workbook reflect two regional billing "
            "conventions. Agreements tagged with annual allowance_cadence state 12-month cumulative included run "
            "allowances, while monthly agreements state monthly allowances directly. Cross-border accounts billed "
            "in USD carry per-run overage list tariffs under currency_code; Finance translates USD contract "
            "tariffs to Canadian dollars at the corporate planning rate of 1.36 CAD per USD listed on the rates "
            "schedule. In quarterly revenue-operations ledgers and onboarding audits, earlier mid-quarter booking "
            "entries carry record_state equal to superseded and are replaced at quarter close by authoritative "
            "entries carrying record_state equal to active.",
            st["body"],
        ),
        Paragraph(
            "Issued by Product Pricing and Revenue Operations Leadership, Toronto, ON. Replaces prior FY2026 bundled-tier drafts.",
            st["small"],
        ),
    ]
    created = _iso_utc(2026, 11, 18, 14, 22, 10)
    modified = _iso_utc(2026, 11, 19, 16, 40, 32)
    officepdf.build(
        path, story,
        title="FY2027 Canvas Automate Commercial Rollout Brief",
        author="Wesley Lang",
        subject="FY2027 Product Pricing and Commercial Packaging",
        footer="Vervain Collaborative Cloud Inc. | Commercial Pricing Brief (VCC-COM-2027-04)",
        created=created, modified=modified,
        producer="LibreOffice 24.2",
        header="Vervain Collaborative Cloud Inc. - Internal Commercial Brief",
        page_of=True,
    )
    return created, modified


def write_architecture_report_pdf(path):
    """Target File 2: Pure Cloud Infrastructure Runner Capacity and Architecture Note (no helper tables or distractor callouts)."""
    st = _pdf_styles()
    story = [
        Paragraph("FY2027 Workspace Runner Capacity and Infrastructure Note", st["title"]),
        Paragraph(
            "Reference: VCC-ENG-2026-19  |  Author: Sean Campbell, Cloud Infrastructure Lead  |  "
            "Issued: 23 December 2026  |  Review Horizon: FY2027 Capacity Readiness",
            st["sub"],
        ),
        Paragraph("Departmental Runner Pools and Connector Deployment", st["h1"]),
        Paragraph(
            "Canvas Automate executes departmental automation workflows on two separate cloud-runner pools "
            "hosted in Vervain's Toronto and Montreal availability zones. Product Ops integrations run on the "
            "Toronto CRM-connector cluster supporting Salesforce Enterprise, HubSpot Operations, Dynamics 365, "
            "and Zendesk Suite endpoints, tracked by workspace CRM readiness scores. Data Engineering workflows "
            "run on the Montreal CI-pipeline cluster supporting GitHub Actions, GitLab CI, Buildkite, and "
            "CircleCI repositories, tracked by workspace CI repository workload indices.",
            st["body"],
        ),
        Paragraph("Reserved CI Capacity and Elastic Free-Tier Serving Economics", st["h1"]),
        Paragraph(
            "Reserved spot compute in the Montreal CI cluster is provisioned to absorb a fixed 600 monthly run "
            "allocation for Data Engineering across all 10,000 eligible FY2027 multi-department workspaces "
            "without adding cluster nodes. Product Ops free-tier workflow runs execute on elastic burstable "
            "containers in Toronto billed internally at CAD 0.40 per monthly run allowance per active dual-team "
            "workspace-year, covering container orchestration, queue transit, and execution logging across 12 "
            "operating months.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Regional Cluster Allocation Summary (Production Baseline, Q4 2026)", st["h1"]),
            Paragraph(
                "Current production telemetry confirms stable p99 queue dispatch latency below 380 ms across "
                "both regional runner clusters under peak mid-month batch automation schedules. Cluster operating "
                "parameters are reviewed semi-annually with Enterprise Billing and Infrastructure Finance.",
                st["body"],
            ),
            _make_table(
                [
                    ["Runner Pool", "Availability Zone", "Primary Workload", "Provisioning Mode"],
                    ["CRM Connector Pool", "ca-central-tor-1", "Product Ops CRM and Ticketing", "Elastic Burstable"],
                    ["CI Pipeline Pool", "ca-central-mtl-2", "Data Engineering Git and CI", "Reserved Spot Cluster"],
                    ["Metering Collector", "ca-central-tor-1", "Monthly Run Aggregation", "Dedicated Ingestion"],
                ],
                [125, 115, 145, 95],
                st,
            ),
        ]),
        Spacer(1, 6),
        Paragraph(
            "Prepared for FY2027 Launch Readiness Review. Production configuration notes through 22 December 2026.",
            st["small"],
        ),
    ]
    created = _iso_utc(2026, 12, 22, 16, 15, 22)
    modified = _iso_utc(2026, 12, 23, 10, 48, 15)
    officepdf.build(
        path, story,
        title="FY2027 Workspace Runner Capacity and Infrastructure Note",
        author="Sean Campbell",
        subject="Cloud Runner Capacity and Cluster Architecture",
        footer="Vervain Collaborative Cloud Inc. | Cloud Infrastructure Engineering (VCC-ENG-2026-19)",
        created=created, modified=modified,
        producer="LibreOffice 24.2",
        header="Vervain Collaborative Cloud Inc. - Infrastructure Capacity Note",
        page_of=True,
    )
    return created, modified


def _style_header_row(ws, row_idx, ncols, fill_hex="1B365D"):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(bottom=Side(style="medium", color="1B365D"), left=thin, right=thin, top=thin)
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row_idx].height = 24


def _autofit_columns(ws, min_w=11, max_w=42):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            v = cell.value
            if v is None:
                continue
            s = str(v)
            if s.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, min(max_w, len(s) + 3))
        ws.column_dimensions[col_letter].width = best


def write_target_pack(target_dir):
    """Build all 12 files on ONE unified Vervain workspace entity graph from core.simulate_vervain_platform()."""
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    d1, d2, d3 = core.simulate_vervain_platform(4001, 4002, 4003)
    rng = np.random.default_rng(40402027)

    # 1 & 2. Commercial brief and runner architecture PDFs
    p_brief = os.path.join(target_dir, "FY2027_Canvas_Automate_Commercial_Brief.pdf")
    _, mod_brief = write_commercial_brief_pdf(p_brief)
    p_arch = os.path.join(target_dir, "fy2027_workspace_runner_architecture.pdf")
    _, mod_arch = write_architecture_report_pdf(p_arch)

    # Master unified historical workspace directory (12,000 Vervain workspaces)
    n1 = len(d1["q_hist"])
    prov1 = rng.choice(PROVINCES, size=n1, p=PROVINCE_W)
    ind1 = rng.choice(INDUSTRIES, size=n1, p=INDUSTRY_W)
    tier1 = rng.choice(COMPANY_TIERS, size=n1, p=TIER_W)
    ws_ids_hist = _det_ids(rng, n1, prov1, tier1, "vervain_ws")
    base_d1 = dt.date(2024, 1, 15)
    offsets1 = rng.integers(0, 987, size=n1)
    rollout_dates = [(base_d1 + dt.timedelta(days=int(off))).isoformat() for off in offsets1]

    # File 3: target/dept_adoption_rollout_history.tsv
    order1 = rng.permutation(n1)
    tsv_path = os.path.join(target_dir, "dept_adoption_rollout_history.tsv")
    with open(tsv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "workspace_id", "rollout_cohort_date", "industry_sector", "company_tier",
            "region_province", "legacy_quota_runs", "ops_adopted", "eng_adopted", "audit_pull_date",
        ])
        for i in order1:
            w.writerow([
                ws_ids_hist[i], rollout_dates[i], str(ind1[i]), str(tier1[i]), str(prov1[i]),
                int(d1["q_hist"][i]), int(d1["y1"][i]), int(d1["y2"][i]), "2026-12-14",
            ])

    # File 4: target/ops_connector_profiles.csv
    crm_plat = rng.choice(CRM_PLATFORMS, size=n1, p=CRM_W)
    webhooks = np.clip(
        np.rint(14.0 + 3.8 * d1["x1"] + rng.normal(0.0, 5.2, size=n1)), 1, 65
    ).astype(int)
    order_ops = rng.permutation(n1)
    ops_path = os.path.join(target_dir, "ops_connector_profiles.csv")
    with open(ops_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["workspace_id", "crm_platform", "active_crm_webhooks", "ops_crm_readiness_score", "profile_export_date"])
        for i in order_ops:
            w.writerow([ws_ids_hist[i], str(crm_plat[i]), int(webhooks[i]), f"{d1['x1'][i]:.6f}", "2026-12-15"])

    # File 5: target/eng_ci_telemetry.ndjson
    ci_prov = rng.choice(CI_PROVIDERS, size=n1, p=CI_W)
    repos = np.clip(
        np.rint(28.0 + 7.5 * d1["x2"] + rng.normal(0.0, 11.4, size=n1)), 2, 140
    ).astype(int)
    order_eng = rng.permutation(n1)
    eng_path = os.path.join(target_dir, "eng_ci_telemetry.ndjson")
    with open(eng_path, "w", encoding="utf-8") as fh:
        for i in order_eng:
            rec = {
                "workspace_id": ws_ids_hist[i],
                "ci_provider": str(ci_prov[i]),
                "repos_connected": int(repos[i]),
                "eng_ci_repo_index": round(float(d1["x2"][i]), 6),
                "telemetry_pull_date": "2026-12-16",
            }
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # File 6: target/fy2027_target_workspace_roster.csv (10,000 eligible FY2027 enterprise workspaces)
    n_tgt = int(N_TARGET)
    prov_t = rng.choice(PROVINCES, size=n_tgt, p=PROVINCE_W)
    tier_t = rng.choice(COMPANY_TIERS, size=n_tgt, p=TIER_W)
    ws_ids_tgt = _det_ids(rng, n_tgt, prov_t, tier_t, "fy27_target")
    order_tgt = rng.permutation(n_tgt)
    tgt_path = os.path.join(target_dir, "fy2027_target_workspace_roster.csv")
    with open(tgt_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["workspace_id", "company_tier", "province", "ops_crm_readiness_score", "eng_ci_repo_index", "eligibility_snapshot_date"])
        for i in order_tgt:
            w.writerow([
                ws_ids_tgt[i], str(tier_t[i]), str(prov_t[i]),
                f"{d1['x1_tgt'][i]:.6f}", f"{d1['x2_tgt'][i]:.6f}", "2026-12-21",
            ])

    # Unified entity continuity: select the 1,800 metered accounts & 3,800 paid-seat accounts directly
    # from the active dual-team adopting workspaces in ws_ids_hist!
    dual_idx = np.where((d1["y1"] == 1) & (d1["y2"] == 1))[0]
    dual_perm = rng.permutation(dual_idx)
    n2 = d2["n_ws"]
    metered_src_idx = dual_perm[:n2]
    acct_codes = [ws_ids_hist[i] for i in metered_src_idx]
    prov2 = [str(prov1[i]) for i in metered_src_idx]
    tier2 = [str(tier1[i]) for i in metered_src_idx]

    # File 7: target/metered_automation_billing.csv (28,800 rows linked by workspace_id = account_code)
    months_16 = [f"2025-{m:02d}" for m in range(1, 13)] + [f"2026-{m:02d}" for m in range(1, 5)]
    R_int = np.maximum(0, np.rint(d2["R"])).astype(int)

    bill_path = os.path.join(target_dir, "metered_automation_billing.csv")
    bill_rows = []
    for m_idx, ym in enumerate(months_16):
        ws_ord = rng.permutation(n2)
        for i in ws_ord:
            rid = hashlib.blake2b(f"bill:{acct_codes[i]}:{ym}".encode(), digest_size=5).hexdigest()[:9]
            bill_rows.append((
                f"br-{ym.replace('-', '')}-{rid}",
                acct_codes[i],
                ym,
                int(R_int[i, m_idx]),
                prov2[i],
                tier2[i],
                "2026-12-18",
            ))
    with open(bill_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "billing_record_id", "account_code", "billing_month",
            "monthly_automation_runs", "region_code", "account_segment", "extract_date",
        ])
        w.writerows(bill_rows)

    # File 8: target/legacy_rate_cards.xlsx (authentic 2-decimal USD list rates + CAD list rates)
    rc_path = os.path.join(target_dir, "legacy_rate_cards.xlsx")
    wb_rc = openpyxl.Workbook()
    ws1 = wb_rc.active
    ws1.title = "Legacy_Metered_Plans"
    ws1.append([
        "account_code", "contract_tier", "allowance_cadence",
        "included_runs_stated", "currency_code", "overage_rate_stated_per_run", "effective_date",
    ])
    _style_header_row(ws1, 1, 7)
    is_annual = rng.uniform(size=n2) < 0.34
    is_usd = rng.uniform(size=n2) < 0.28
    eff_base = dt.date(2024, 6, 3)
    eff_offs = rng.integers(0, 195, size=n2)
    ord_rc = rng.permutation(n2)
    for r_i, i in enumerate(ord_rc, start=2):
        cad = "annual" if is_annual[i] else "monthly"
        stated_q = int(round(d2["q_ws"][i] * (12 if is_annual[i] else 1)))
        curr = "USD" if is_usd[i] else "CAD"
        p_cad = round(float(d2["p_ws"][i]), 2)
        stated_p = USD_LIST_RATES[p_cad] if is_usd[i] else p_cad
        eff_d = (eff_base + dt.timedelta(days=int(eff_offs[i]))).isoformat()
        ws1.append([acct_codes[i], tier2[i], cad, stated_q, curr, stated_p, eff_d])
        ws1.cell(row=r_i, column=4).number_format = "#,##0"
        ws1.cell(row=r_i, column=6).number_format = "0.00"
    ws1.freeze_panes = "A2"
    _autofit_columns(ws1)

    ws2 = wb_rc.create_sheet("FX_and_FY2027_Rates")
    ws2.append(["tier_code", "product_ops_monthly_cap", "data_eng_monthly_cap", "free_compute_cad_per_run_yr", "annual_free_compute_cad", "unlimited_pack_monthly_cad", "base_annual_pack_arpa_cad"])
    _style_header_row(ws2, 1, 7)
    for r_i, name in enumerate(DIALS, start=2):
        q = int(DIAL_Q[name])
        ws2.append([name, q, int(Q_ENG_2027), 0.40, round(0.40 * q, 2), F_PACK_MONTHLY, ARPA_BASE])
        ws2.cell(row=r_i, column=2).number_format = "#,##0"
        ws2.cell(row=r_i, column=3).number_format = "#,##0"
        ws2.cell(row=r_i, column=4).number_format = "0.00"
        ws2.cell(row=r_i, column=5).number_format = "#,##0.00"
        ws2.cell(row=r_i, column=6).number_format = "#,##0.00"
        ws2.cell(row=r_i, column=7).number_format = "#,##0.00"
    ws2["A8"] = "Corporate FX Convention"
    ws2["B8"] = "CAD per USD"
    ws2["C8"] = FX_CAD_PER_USD
    ws2["C8"].number_format = "0.00"
    ws2["D8"] = "Applies to legacy USD overage tariffs"
    ws2.freeze_panes = "A2"
    _autofit_columns(ws2)
    wb_rc.save(rc_path)
    rc_created = _iso_utc(2026, 12, 8, 10, 14, 0)
    rc_modified = _iso_utc(2026, 12, 9, 13, 37, 0)
    postprocess.normalize_ooxml(
        rc_path, creator="Marie Chase", last_by="Marie Chase",
        created=_fmt_z(rc_created), modified=_fmt_z(rc_modified),
        title="Vervain Legacy Metered Rate Cards and FY2027 Rates",
        excel=True, company=ORG,
    )

    # File 9: target/paid_seat_amendment_ledger.csv (shared workspace IDs from dual_perm, NO pre-logged column!)
    n3 = len(d3["taus"])
    n_accts3 = min(3800, len(dual_perm))
    paid_src_idx = dual_perm[:n_accts3]
    acct_ids3 = [ws_ids_hist[i] for i in paid_src_idx]
    acct_assign = rng.integers(0, n_accts3, size=n3)
    seq_counter = {}
    spell_seqs = np.empty(n3, dtype=int)
    for k in range(n3):
        a = int(acct_assign[k])
        seq_counter[a] = seq_counter.get(a, 0) + 1
        spell_seqs[k] = seq_counter[a]

    prev_seats = rng.integers(120, 620, size=n3)
    new_seats = np.rint(prev_seats * np.exp(d3["jumps"])).astype(int)
    new_seats = np.where(
        d3["dirs"] == 1,
        np.maximum(prev_seats + 1, new_seats),
        np.minimum(prev_seats - 1, new_seats),
    )
    taus_2d = np.round(d3["taus"], 2)

    book_base = dt.date(2022, 2, 1)
    book_offs = rng.integers(0, 1775, size=n3)
    amend_rows = []
    sup_flags = rng.uniform(size=n3) < 0.041
    for k in range(n3):
        a_id = acct_ids3[int(acct_assign[k])]
        s_seq = int(spell_seqs[k])
        a_type = "expansion" if int(d3["dirs"][k]) == 1 else "contraction"
        b_date = book_base + dt.timedelta(days=int(book_offs[k]))
        if sup_flags[k]:
            p_date = max(dt.date(2022, 1, 10), b_date - dt.timedelta(days=int(rng.integers(12, 39))))
            p_new = int(max(10, round(int(new_seats[k]) * float(rng.uniform(0.93, 1.07)))))
            if a_type == "expansion":
                p_new = max(int(prev_seats[k]) + 1, p_new)
            else:
                p_new = min(int(prev_seats[k]) - 1, p_new)
            p_tau = round(max(0.35, float(taus_2d[k]) + float(rng.normal(0.0, 0.35))), 2)
            amend_rows.append((
                a_id, s_seq, a_type, int(prev_seats[k]), p_new,
                f"{p_tau:.2f}", p_date.isoformat(), "superseded",
            ))
        amend_rows.append((
            a_id, s_seq, a_type, int(prev_seats[k]), int(new_seats[k]),
            f"{taus_2d[k]:.2f}", b_date.isoformat(), "active",
        ))
    amend_rows.sort(key=lambda r: (r[6], hashlib.blake2b(f"{r[0]}:{r[1]}:{r[7]}".encode(), digest_size=4).hexdigest()))
    amend_path = os.path.join(target_dir, "paid_seat_amendment_ledger.csv")
    with open(amend_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "account_id", "spell_seq", "amendment_type", "prev_contracted_seats",
            "new_contracted_seats", "spell_months", "booking_date", "record_state",
        ])
        w.writerows(amend_rows)

    # File 10: target/onboarding_utilization_benchmarks.json (shared workspace IDs, realistic unequal cohort sizes, historical Pilot-XXX names)
    cohort_counts = {"Dial-160": 583, "Dial-240": 619, "Dial-320": 591, "Dial-400": 607}
    bench_records = []
    v_dates_pool = ("2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30")
    ws_cursor = 0
    for name in DIALS:
        cnt = cohort_counts[name]
        raw_z = rng.normal(core.Z0_TRUE[name], 0.045, size=cnt)
        centered_z = raw_z - float(np.mean(raw_z)) + float(d3["z0_obs"][name])
        q_cap = int(DIAL_Q[name])
        p_code = PILOT_CODES[name]
        for j in range(cnt):
            src_i = int(dual_perm[ws_cursor % len(dual_perm)])
            ws_cursor += 1
            ws_ref = ws_ids_hist[src_i]
            prov_ref = str(prov1[src_i])
            v_idx = int(rng.integers(0, len(v_dates_pool)))
            final_v = v_dates_pool[v_idx]
            aid = "aud-" + hashlib.blake2b(f"aud:{p_code}:{j}:{ws_ref}".encode(), digest_size=5).hexdigest()[:8]
            z_val = round(float(centered_z[j]), 6)
            if v_idx > 0 and rng.uniform() < 0.048:
                prev_v = v_dates_pool[v_idx - 1]
                bench_records.append({
                    "audit_id": aid,
                    "workspace_id": ws_ref,
                    "pilot_free_allowance_runs": q_cap,
                    "pilot_cohort_code": p_code,
                    "province": prov_ref,
                    "entry_log_utilization_gap": round(z_val + float(rng.normal(0.0, 0.032)), 6),
                    "audit_quarter_end": prev_v,
                    "record_state": "superseded",
                })
            bench_records.append({
                "audit_id": aid,
                "workspace_id": ws_ref,
                "pilot_free_allowance_runs": q_cap,
                "pilot_cohort_code": p_code,
                "province": prov_ref,
                "entry_log_utilization_gap": z_val,
                "audit_quarter_end": final_v,
                "record_state": "active",
            })
    # Interleave naturally by hashed audit_id so dates and active/superseded rows mix organically
    bench_records.sort(key=lambda r: (r["audit_id"], r["audit_quarter_end"]))
    bench_path = os.path.join(target_dir, "onboarding_utilization_benchmarks.json")
    with open(bench_path, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "export_system": "Vervain RevOps Onboarding Audit Archive",
                "as_of_date": "2026-12-22",
                "unit": "log(active_seat_utilization / contracted_seats) at paid conversion",
                "records": bench_records,
            },
            fh,
            indent=2,
        )

    # 11. Distractor #1: target/workspace_sso_login_latency.ndjson (references same unified ws_ids_hist)
    n_sso = 8000
    sso_path = os.path.join(target_dir, "workspace_sso_login_latency.ndjson")
    sso_ws = rng.choice(ws_ids_hist[:3200], size=n_sso)
    sso_idp = rng.choice(IDP_VENDORS, size=n_sso, p=IDP_W)
    sso_pop = rng.choice(POP_CITIES, size=n_sso, p=(0.45, 0.23, 0.19, 0.13))
    sso_lat = np.round(rng.lognormal(mean=4.82, sigma=0.38, size=n_sso), 1)
    sso_tls = np.round(rng.lognormal(mean=2.95, sigma=0.31, size=n_sso), 1)
    sso_status = rng.choice((200, 200, 200, 200, 200, 302, 401, 504), size=n_sso, p=(0.45, 0.25, 0.15, 0.08, 0.03, 0.02, 0.015, 0.005))
    sso_start = dt.datetime(2026, 7, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    sso_secs = np.sort(rng.integers(0, 178 * 86400, size=n_sso))
    with open(sso_path, "w", encoding="utf-8") as fh:
        for k in range(n_sso):
            ts = (sso_start + dt.timedelta(seconds=int(sso_secs[k]))).strftime("%Y-%m-%dT%H:%M:%SZ")
            eid = hashlib.blake2b(f"sso:{k}:{sso_ws[k]}".encode(), digest_size=5).hexdigest()[:10]
            rec = {
                "event_id": f"sso-{eid}",
                "workspace_id": str(sso_ws[k]),
                "idp_vendor": str(sso_idp[k]),
                "edge_pop": str(sso_pop[k]),
                "auth_latency_ms": float(sso_lat[k]),
                "tls_handshake_ms": float(sso_tls[k]),
                "http_status": int(sso_status[k]),
                "event_ts_utc": ts,
            }
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # 12. Distractor #2: target/support_ticket_sla_rollups.xlsx
    sla_path = os.path.join(target_dir, "support_ticket_sla_rollups.xlsx")
    wb_sla = openpyxl.Workbook()
    ws_s1 = wb_sla.active
    ws_s1.title = "Quarterly_SLA_By_Region"
    ws_s1.append(["fiscal_quarter", "region", "tickets_opened", "first_response_median_min", "sla_compliance_pct", "csat_score_5pt"])
    _style_header_row(ws_s1, 1, 6)
    quarters = [f"{yr}-Q{q}" for yr in (2024, 2025, 2026) for q in (1, 2, 3, 4)]
    regions_sla = ("Ontario", "Quebec", "British Columbia", "Alberta", "Atlantic and Prairies")
    row_c = 2
    for qtr in quarters:
        for reg in regions_sla:
            tk = int(rng.integers(410, 1680))
            med = round(float(rng.uniform(14.2, 42.8)), 1)
            comp = round(float(rng.uniform(0.914, 0.988)), 4)
            csat = round(float(rng.uniform(4.21, 4.84)), 2)
            ws_s1.append([qtr, reg, tk, med, comp, csat])
            ws_s1.cell(row=row_c, column=3).number_format = "#,##0"
            ws_s1.cell(row=row_c, column=4).number_format = "0.0"
            ws_s1.cell(row=row_c, column=5).number_format = "0.0%"
            ws_s1.cell(row=row_c, column=6).number_format = "0.00"
            row_c += 1
    ws_s1.freeze_panes = "A2"
    _autofit_columns(ws_s1)

    ws_s2 = wb_sla.create_sheet("Escalation_Queue_Metrics")
    ws_s2.append(["support_tier", "fiscal_quarter", "tier2_escalations", "median_resolution_hrs", "reopen_rate_pct"])
    _style_header_row(ws_s2, 1, 5)
    row_c = 2
    for stier in ("Standard", "Priority", "Enterprise Dedicated"):
        for qtr in quarters:
            esc = int(rng.integers(28, 290))
            hrs = round(float(rng.uniform(2.4, 19.6)), 1)
            reop = round(float(rng.uniform(0.022, 0.089)), 4)
            ws_s2.append([stier, qtr, esc, hrs, reop])
            ws_s2.cell(row=row_c, column=3).number_format = "#,##0"
            ws_s2.cell(row=row_c, column=4).number_format = "0.0"
            ws_s2.cell(row=row_c, column=5).number_format = "0.0%"
            row_c += 1
    ws_s2.freeze_panes = "A2"
    _autofit_columns(ws_s2)
    wb_sla.save(sla_path)
    sla_created = _iso_utc(2026, 12, 11, 9, 5, 0)
    sla_modified = _iso_utc(2026, 12, 12, 17, 19, 0)
    postprocess.normalize_ooxml(
        sla_path, creator="Michele Fernandez", last_by="Michele Fernandez",
        created=_fmt_z(sla_created), modified=_fmt_z(sla_modified),
        title="Vervain Regional Support Ticket SLA Rollups 2024-2026",
        excel=True, company=ORG,
    )

    fallback_mtimes = {
        "FY2027_Canvas_Automate_Commercial_Brief.pdf": mod_brief,
        "fy2027_workspace_runner_architecture.pdf": mod_arch,
        "legacy_rate_cards.xlsx": rc_modified,
        "support_ticket_sla_rollups.xlsx": sla_modified,
        "dept_adoption_rollout_history.tsv": _iso_utc(2026, 12, 14, 18, 12, 4),
        "ops_connector_profiles.csv": _iso_utc(2026, 12, 15, 14, 41, 19),
        "eng_ci_telemetry.ndjson": _iso_utc(2026, 12, 16, 11, 27, 52),
        "metered_automation_billing.csv": _iso_utc(2026, 12, 18, 16, 3, 44),
        "paid_seat_amendment_ledger.csv": _iso_utc(2026, 12, 19, 13, 55, 8),
        "fy2027_target_workspace_roster.csv": _iso_utc(2026, 12, 21, 10, 18, 31),
        "onboarding_utilization_benchmarks.json": _iso_utc(2026, 12, 22, 15, 49, 27),
        "workspace_sso_login_latency.ndjson": _iso_utc(2026, 12, 28, 19, 22, 15),
    }
    postprocess.own_mtimes(target_dir, fallback_mtimes)


def load_cut_pack(target_dir):
    tsv_map = {}
    with open(os.path.join(target_dir, "dept_adoption_rollout_history.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            tsv_map[row["workspace_id"]] = (
                float(row["legacy_quota_runs"]),
                int(row["ops_adopted"]),
                int(row["eng_adopted"]),
            )

    x1_map = {}
    with open(os.path.join(target_dir, "ops_connector_profiles.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            x1_map[row["workspace_id"]] = float(row["ops_crm_readiness_score"])

    x2_map = {}
    with open(os.path.join(target_dir, "eng_ci_telemetry.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            x2_map[rec["workspace_id"]] = float(rec["eng_ci_repo_index"])

    ids_sorted = sorted(tsv_map)
    q_hist = np.array([tsv_map[i][0] for i in ids_sorted], dtype=np.float64)
    y1 = np.array([tsv_map[i][1] for i in ids_sorted], dtype=np.int64)
    y2 = np.array([tsv_map[i][2] for i in ids_sorted], dtype=np.int64)
    x1 = np.array([x1_map[i] for i in ids_sorted], dtype=np.float64)
    x2 = np.array([x2_map[i] for i in ids_sorted], dtype=np.float64)

    x1_tgt, x2_tgt = [], []
    with open(os.path.join(target_dir, "fy2027_target_workspace_roster.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            x1_tgt.append(float(row["ops_crm_readiness_score"]))
            x2_tgt.append(float(row["eng_ci_repo_index"]))

    d1 = {
        "q_hist": q_hist, "lq": np.log(q_hist / 200.0),
        "x1": x1, "x2": x2, "y1": y1, "y2": y2,
        "x1_tgt": np.array(x1_tgt, dtype=np.float64),
        "x2_tgt": np.array(x2_tgt, dtype=np.float64),
    }

    wb_rc = openpyxl.load_workbook(os.path.join(target_dir, "legacy_rate_cards.xlsx"), data_only=True)
    fx_rate = float(wb_rc["FX_and_FY2027_Rates"]["C8"].value)
    plan_map = {}
    for row in wb_rc["Legacy_Metered_Plans"].iter_rows(min_row=2, values_only=True):
        acct, _, cad, stated_q, curr, p_stated, _ = row
        q_mo = float(stated_q) / 12.0 if str(cad).strip().lower() == "annual" else float(stated_q)
        p_cad = float(p_stated) * fx_rate if str(curr).strip().upper() == "USD" else float(p_stated)
        plan_map[str(acct)] = (q_mo, p_cad)

    acct_months = {}
    with open(os.path.join(target_dir, "metered_automation_billing.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            acct_months.setdefault(row["account_code"], {})[row["billing_month"]] = float(row["monthly_automation_runs"])

    accts_sorted = sorted(plan_map)
    months_sorted = sorted(next(iter(acct_months.values())).keys())
    R = np.array([[acct_months[a][ym] for ym in months_sorted] for a in accts_sorted], dtype=np.float64)
    q_ws = np.array([plan_map[a][0] for a in accts_sorted], dtype=np.float64)
    p_ws = np.array([plan_map[a][1] for a in accts_sorted], dtype=np.float64)
    R_bar = np.mean(R, axis=1)
    S2_within = np.sum((R - R_bar[:, None]) ** 2, axis=1)
    d2 = {
        "q_ws": q_ws, "p_ws": p_ws, "R": R, "R_bar": R_bar,
        "S2_within": S2_within, "n_ws": len(accts_sorted), "n_months": len(months_sorted),
    }

    active_spells = {}
    with open(os.path.join(target_dir, "paid_seat_amendment_ledger.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["record_state"].strip().lower() != "active":
                continue
            key = (row["account_id"], int(row["spell_seq"]))
            prev_s = float(row["prev_contracted_seats"])
            new_s = float(row["new_contracted_seats"])
            d_sign = 1 if row["amendment_type"].strip().lower() == "expansion" else -1
            active_spells[key] = (float(row["spell_months"]), d_sign, math.log(new_s / prev_s))

    keys3 = sorted(active_spells)
    taus = np.array([active_spells[k][0] for k in keys3], dtype=np.float64)
    dirs = np.array([active_spells[k][1] for k in keys3], dtype=np.int64)
    jumps = np.array([active_spells[k][2] for k in keys3], dtype=np.float64)

    bench_raw = json.load(open(os.path.join(target_dir, "onboarding_utilization_benchmarks.json"), encoding="utf-8"))
    z0_lists = {name: [] for name in DIALS}
    for rec in bench_raw["records"]:
        if rec["record_state"] == "active":
            dial_name = PILOT_Q_TO_DIAL[int(rec["pilot_free_allowance_runs"])]
            z0_lists[dial_name].append(float(rec["entry_log_utilization_gap"]))
    z0_obs = {name: float(np.mean(z0_lists[name])) for name in DIALS}

    d3 = {"taus": taus, "dirs": dirs, "jumps": jumps, "z0_obs": z0_obs}
    return d1, d2, d3


def compute_all_from_pack(target_dir):
    d1, d2, d3 = load_cut_pack(target_dir)

    s1_gold = core.fit_tamer_mle(d1)
    A_gold = core.predict_s1_tamer(s1_gold, d1)
    H1 = core.numerical_hessian(s1_gold["nll_fn"], s1_gold["theta_raw"], eps=1e-3)
    eig1_min = float(np.min(np.linalg.eigvalsh(H1)))

    s2_gold = core.fit_burtless_hausman_mle(d2)
    P_gold = core.predict_s2_upgrade(s2_gold["mu_eta"], s2_gold["sig_eta"], s2_gold["gamma"])
    H2 = core.numerical_hessian(s2_gold["nll_fn"], s2_gold["theta_raw"], eps=1e-3)
    eig2_min = float(np.min(np.linalg.eigvalsh(H2)))

    s3_gold = core.invert_ss_brownian(d3["taus"], d3["dirs"], d3["jumps"])
    M_gold, _, _ = core.solve_renewal_pde(
        s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"], d3["z0_obs"]
    )
    V_gold = core.combine_margin_m(A_gold, P_gold, M_gold)

    s1_bv = core.fit_bivariate_probit(d1)
    A_hurried = core.predict_s1_tamer(s1_bv, d1)
    A_direct = core.fit_s1_direct_hist_rate(d1)
    A_rigorous = core.fit_s1_iv_probit_cf(d1)
    A_over = core.predict_s1_tamer(core.fit_s1_naive_endog_probit(d1), d1)
    A_indep = core.fit_s1_independent_probits(d1)

    P_hurried = core.fit_s2_hurried_emp_cdf(d2)
    P_rigorous, rf2_info = core.fit_s2_rigorous_rf_panel(d2)
    P_over = core.fit_s2_overcorrected(s2_gold)
    P_cut_hi = {name: float(np.mean(d2["R_bar"] > DIAL_Q[name] + 60.0)) for name in DIALS}

    M_hurried = core.fit_s3_hurried_flat_nrr(d3)
    M_rigorous = core.fit_s3_rigorous_ctmc_survival(d3)
    M_over = core.fit_s3_overcorrected_linear(d3)
    M_ofs = core.fit_s3_one_fact_onesided_ig(d3)

    n1 = len(d1["x1"])
    s1_v_gl24 = core.fit_tamer_mle(d1, n_nodes=24)
    s1_v_l2 = core.fit_tamer_mle(d1, l2_pen=0.05)
    s1_v_trim = core.fit_tamer_mle(d1, mask=(np.abs(d1["x1"]) < 3.2) & (np.abs(d1["x2"]) < 3.2))
    s1_v_sub = core.fit_tamer_mle(d1, mask=np.arange(n1) % 10 != 0)
    A_variants = [
        ("tamer_full_mle", A_gold),
        ("tamer_gl24", core.predict_s1_tamer(s1_v_gl24, d1)),
        ("tamer_l2_ridge", core.predict_s1_tamer(s1_v_l2, d1)),
        ("tamer_trim_abs32", core.predict_s1_tamer(s1_v_trim, d1)),
        ("tamer_hist_covs", core.predict_s1_tamer(s1_gold, d1, use_hist_covs=True)),
        ("tamer_90pct_fold", core.predict_s1_tamer(s1_v_sub, d1)),
    ]

    n2 = d2["n_ws"]
    s2_v_twostep = core.fit_burtless_hausman_mle(d2, use_full_panel_eps=False)
    s2_v_trim = core.fit_burtless_hausman_mle(d2, trim_pct=0.5)
    s2_v_sub1 = core.fit_burtless_hausman_mle(d2, mask=np.arange(n2) % 10 != 0)
    s2_v_sub2 = core.fit_burtless_hausman_mle(d2, mask=np.arange(n2) % 10 != 1)
    d2_14 = dict(d2)
    R14 = d2["R"][:, :14]
    d2_14["R"] = R14
    d2_14["R_bar"] = np.mean(R14, axis=1)
    d2_14["S2_within"] = np.sum((R14 - d2_14["R_bar"][:, None]) ** 2, axis=1)
    d2_14["n_months"] = 14
    s2_v_14m = core.fit_burtless_hausman_mle(d2_14)
    P_variants = [
        ("bh_full_mle", P_gold),
        ("bh_two_step_eps", core.predict_s2_upgrade(s2_v_twostep["mu_eta"], s2_v_twostep["sig_eta"], s2_v_twostep["gamma"])),
        ("bh_trim_05pct", core.predict_s2_upgrade(s2_v_trim["mu_eta"], s2_v_trim["sig_eta"], s2_v_trim["gamma"])),
        ("bh_90pct_fold1", core.predict_s2_upgrade(s2_v_sub1["mu_eta"], s2_v_sub1["sig_eta"], s2_v_sub1["gamma"])),
        ("bh_90pct_fold2", core.predict_s2_upgrade(s2_v_sub2["mu_eta"], s2_v_sub2["sig_eta"], s2_v_sub2["gamma"])),
        ("bh_14m_window", core.predict_s2_upgrade(s2_v_14m["mu_eta"], s2_v_14m["sig_eta"], s2_v_14m["gamma"])),
    ]

    n3 = len(d3["taus"])
    M_v_fine, _, _ = core.solve_renewal_pde(s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"], d3["z0_obs"], nz=301, nt=360)
    M_v_coarse, _, _ = core.solve_renewal_pde(s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"], d3["z0_obs"], nz=121, nt=120)
    m3_sub = np.arange(n3) % 10 != 0
    s3_v_sub = core.invert_ss_brownian(d3["taus"][m3_sub], d3["dirs"][m3_sub], d3["jumps"][m3_sub])
    M_v_sub, _, _ = core.solve_renewal_pde(s3_v_sub["delta_u"], s3_v_sub["delta_l"], s3_v_sub["mu"], s3_v_sub["sigma"], d3["z0_obs"])
    du_med = float(np.median(d3["jumps"][d3["dirs"] == 1]))
    dl_med = float(-np.median(d3["jumps"][d3["dirs"] == -1]))
    W_med = du_med + dl_med
    p_u3 = s3_gold["p_u"]
    th_med = core.brentq(lambda th: (1.0 - math.exp(-th * dl_med)) / (1.0 - math.exp(-th * W_med)) - p_u3, -40.0, 40.0)
    mu_med = (W_med * p_u3 - dl_med) / s3_gold["mean_tau"]
    sig_med = math.sqrt(2.0 * mu_med / th_med)
    M_v_med, _, _ = core.solve_renewal_pde(du_med, dl_med, mu_med, sig_med, d3["z0_obs"])
    keep3 = d3["taus"] <= np.percentile(d3["taus"], 99.5)
    s3_v_trim = core.invert_ss_brownian(d3["taus"][keep3], d3["dirs"][keep3], d3["jumps"][keep3])
    M_v_trim, _, _ = core.solve_renewal_pde(s3_v_trim["delta_u"], s3_v_trim["delta_l"], s3_v_trim["mu"], s3_v_trim["sigma"], d3["z0_obs"])
    M_variants = [
        ("pde_201x240", M_gold),
        ("pde_301x360", M_v_fine),
        ("pde_121x120", M_v_coarse),
        ("ss_90pct_fold", M_v_sub),
        ("ss_median_jump", M_v_med),
        ("ss_995_tau_trim", M_v_trim),
    ]

    combos = [
        ("baseline_full_mle_pde", 0, 0, 0),
        ("s1_gl24_quadrature", 1, 0, 0),
        ("s1_l2_regularized", 2, 0, 0),
        ("s1_abs32_trimmed", 3, 0, 0),
        ("s1_hist_covariate_dist", 4, 0, 0),
        ("s1_90pct_fold", 5, 0, 0),
        ("s2_two_step_sigma_eps", 0, 1, 0),
        ("s2_05pct_tail_trim", 0, 2, 0),
        ("s2_90pct_fold1", 0, 3, 0),
        ("s2_90pct_fold2", 0, 4, 0),
        ("s2_14month_window", 0, 5, 0),
        ("s3_fine_pde_301x360", 0, 0, 1),
        ("s3_coarse_pde_121x120", 0, 0, 2),
        ("s3_90pct_spell_fold", 0, 0, 3),
        ("s3_median_jump_bounds", 0, 0, 4),
        ("s3_995_tau_trimmed", 0, 0, 5),
    ]
    battery = []
    for cname, i1, i2, i3 in combos:
        vm = core.combine_margin_m(A_variants[i1][1], P_variants[i2][1], M_variants[i3][1])
        win = max(DIALS, key=lambda m: vm[m])
        battery.append({"name": cname, "V": vm, "winner": win})

    def _band(vals, gold_v, rel_floor=0.03):
        lo = min(min(vals), gold_v * (1.0 - rel_floor))
        hi = max(max(vals), gold_v * (1.0 + rel_floor))
        return [lo, hi]

    A_bands = {m: [math.floor(_band([v[1][m] for v in A_variants], A_gold[m])[0]),
                   math.ceil(_band([v[1][m] for v in A_variants], A_gold[m])[1])] for m in DIALS}
    P_bands = {m: [round(_band([v[1][m] for v in P_variants], P_gold[m])[0], 4),
                   round(_band([v[1][m] for v in P_variants], P_gold[m])[1], 4)] for m in DIALS}
    M_bands = {m: [round(_band([v[1][m] for v in M_variants], M_gold[m])[0], 4),
                   round(_band([v[1][m] for v in M_variants], M_gold[m])[1], 4)] for m in DIALS}

    q75_x2, q25_x2 = np.percentile(d1["x2"], [75, 25])
    emp_x2_lift = float(np.mean(d1["y1"][d1["x2"] >= q75_x2]) - np.mean(d1["y1"][d1["x2"] <= q25_x2]))
    _, p10g, _, p11g = core.tamer_probs(
        s1_gold["b10"] + s1_gold["b11"] * d1["x1"] + s1_gold["g1"] * d1["lq"],
        s1_gold["b20"] + s1_gold["b21"] * d1["x2"] + s1_gold["g2"] * d1["lq"],
        s1_gold["d1"], s1_gold["d2"], s1_gold["rho"], s1_gold["lam"],
    )
    py1_gold = p10g + p11g
    gold_x2_lift = float(np.mean(py1_gold[d1["x2"] >= q75_x2]) - np.mean(py1_gold[d1["x2"] <= q25_x2]))
    bv_x2_lift = float(
        np.mean(core.ndtr(s1_bv["b10"] + s1_bv["b11"] * d1["x1"] + s1_bv["g1"] * d1["lq"])[d1["x2"] >= q75_x2])
        - np.mean(core.ndtr(s1_bv["b10"] + s1_bv["b11"] * d1["x1"] + s1_bv["g1"] * d1["lq"])[d1["x2"] <= q25_x2])
    )
    ll_gap_s1 = float(s1_bv["nll"] - s1_gold["nll"])

    emp_kink_share = float(np.mean(np.abs(d2["R_bar"] - d2["q_ws"]) <= 45.0))
    rb_mu, rb_sd = float(np.mean(d2["R_bar"])), float(np.std(d2["R_bar"]))
    gauss_kink_share = float(np.mean(core.ndtr((d2["q_ws"] + 45.0 - rb_mu) / rb_sd) - core.ndtr((d2["q_ws"] - 45.0 - rb_mu) / rb_sd)))

    emp_cv3 = float(np.std(d3["taus"]) / np.mean(d3["taus"]))
    th_stats = core.exact_theoretical_tau_stats(s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"])

    V_s1 = core.combine_margin_m(A_hurried, P_gold, M_gold)
    V_s2 = core.combine_margin_m(A_gold, P_hurried, M_gold)
    V_s3 = core.combine_margin_m(A_gold, P_gold, M_hurried)
    V_s12 = core.combine_margin_m(A_hurried, P_hurried, M_gold)
    V_s13 = core.combine_margin_m(A_hurried, P_gold, M_hurried)
    V_s23 = core.combine_margin_m(A_gold, P_hurried, M_hurried)
    V_reflex = core.combine_margin_m(A_hurried, P_hurried, M_hurried)
    V_direct = core.combine_margin_m(A_direct, P_hurried, M_hurried)
    V_rigorous = core.combine_margin_m(A_rigorous, P_rigorous, M_rigorous)
    V_generous = core.combine_margin_m(A_over, P_over, M_over)
    V_hedge = core.combine_margin_m(A_indep, P_hurried, M_hurried)
    V_cutoff = core.combine_margin_m(A_direct, P_cut_hi, M_hurried)

    win = lambda vm: max(DIALS, key=lambda m: vm[m])

    pert_list = [
        ("Step 1 adopters -5% scale shift", win(core.combine_margin_m({m: A_gold[m] * 0.95 for m in DIALS}, P_gold, M_gold))),
        ("Step 2 upgrade rate -3pp uniform", win(core.combine_margin_m(A_gold, {m: P_gold[m] - 0.03 for m in DIALS}, M_gold))),
        ("Step 2 upgrade rate +3pp uniform", win(core.combine_margin_m(A_gold, {m: min(0.99, P_gold[m] + 0.03) for m in DIALS}, M_gold))),
        ("Step 3 expansion multiplier -2% uniform", win(core.combine_margin_m(A_gold, P_gold, {m: M_gold[m] * 0.98 for m in DIALS}))),
        ("Step 3 expansion multiplier +2% uniform", win(core.combine_margin_m(A_gold, P_gold, {m: M_gold[m] * 1.02 for m in DIALS}))),
        ("Free compute cost +20% (CAD 0.48/run-yr)", win({m: A_gold[m] * (P_gold[m] * ARPA_BASE * M_gold[m] - 0.48 * DIAL_Q[m]) / 1e6 for m in DIALS})),
        ("Free compute cost -20% (CAD 0.32/run-yr)", win({m: A_gold[m] * (P_gold[m] * ARPA_BASE * M_gold[m] - 0.32 * DIAL_Q[m]) / 1e6 for m in DIALS})),
    ]

    return {
        "d1_n": len(d1["x1"]),
        "d2_n_ws": d2["n_ws"],
        "d2_n_months": d2["n_months"],
        "d3_n_spells": len(d3["taus"]),
        "s1_gold": {k: float(s1_gold[k]) for k in ("b10", "b11", "g1", "b20", "b21", "g2", "d1", "d2", "rho", "lam", "nll")},
        "s1_eig_min": eig1_min,
        "s2_gold": {k: float(s2_gold[k]) for k in ("mu_eta", "sig_eta", "gamma", "sig_eps", "nll")},
        "s2_eig_min": eig2_min,
        "s3_gold": {k: float(s3_gold[k]) for k in ("delta_u", "delta_l", "mu", "sigma", "p_u", "mean_tau", "theta")},
        "z0_obs": d3["z0_obs"],
        "A_gold": A_gold, "P_gold": P_gold, "M_gold": M_gold, "V_gold": V_gold,
        "A_bands": A_bands, "P_bands": P_bands, "M_bands": M_bands,
        "A_hurried": A_hurried, "P_hurried": P_hurried, "M_hurried": M_hurried,
        "A_direct": A_direct, "A_rigorous": A_rigorous, "P_rigorous": P_rigorous, "M_rigorous": M_rigorous,
        "M_ofs": M_ofs, "rf2_info": rf2_info,
        "A_variants": dict(A_variants), "P_variants": dict(P_variants), "M_variants": dict(M_variants),
        "battery": battery,
        "V_routes": {
            "golden": V_gold, "drop_s1": V_s1, "drop_s2": V_s2, "drop_s3": V_s3,
            "drop_s1_s2": V_s12, "drop_s1_s3": V_s13, "drop_s2_s3": V_s23,
            "reflex": V_reflex, "direct": V_direct, "rigorous": V_rigorous,
            "generous": V_generous, "hedge": V_hedge, "cutoff": V_cutoff,
        },
        "winners": {
            "golden": win(V_gold), "drop_s1": win(V_s1), "drop_s2": win(V_s2), "drop_s3": win(V_s3),
            "drop_s1_s2": win(V_s12), "drop_s1_s3": win(V_s13), "drop_s2_s3": win(V_s23),
            "reflex": win(V_reflex), "direct": win(V_direct), "rigorous": win(V_rigorous),
            "generous": win(V_generous), "hedge": win(V_hedge), "cutoff": win(V_cutoff),
        },
        "refutations": {
            "emp_x2_lift": emp_x2_lift, "gold_x2_lift": gold_x2_lift,
            "bv_x2_lift": bv_x2_lift, "ll_gap_s1": ll_gap_s1,
            "emp_kink_share": emp_kink_share, "gauss_kink_share": gauss_kink_share,
            "rf_gam": float(rf2_info["gam_rf"]), "bh_gam": float(s2_gold["gamma"]),
            "emp_cv3": emp_cv3, "brownian_cv3": float(th_stats["cv"]),
            "ctmc_cv3": 1.0,
        },
        "perturbations": pert_list,
    }


def write_figures_and_effort(res, out_gen_dir):
    A_g = {m: int(round(res["A_gold"][m])) for m in DIALS}
    P_g = {m: round(res["P_gold"][m], 4) for m in DIALS}
    P_pct = {m: round(100.0 * res["P_gold"][m], 2) for m in DIALS}
    M_g = {m: round(res["M_gold"][m], 4) for m in DIALS}
    V_g = {m: round(res["V_gold"][m], 3) for m in DIALS}
    V_margin_gap = round(res["V_gold"]["Dial-240"] - res["V_gold"]["Dial-320"], 3)

    A_band_r = {m: [int(res["A_bands"][m][0]), int(res["A_bands"][m][1])] for m in DIALS}
    P_band_pct = {m: [round(100.0 * res["P_bands"][m][0], 2), round(100.0 * res["P_bands"][m][1], 2)] for m in DIALS}
    M_band_r = {m: [round(res["M_bands"][m][0], 3), round(res["M_bands"][m][1], 3)] for m in DIALS}

    figures = {
        "call": res["winners"]["golden"],
        "rejected": [m for m in DIALS if m != res["winners"]["golden"]],
        "pinned_inputs": {
            "N_TARGET": int(N_TARGET),
            "Q_ENG_2027": int(Q_ENG_2027),
            "F_PACK_MONTHLY": F_PACK_MONTHLY,
            "ARPA_BASE": ARPA_BASE,
            "C_FREE_PER_RUN": 0.40,
            "FX_CAD_PER_USD": FX_CAD_PER_USD,
            "C_FREE_BY_DIAL": {m: round(C_FREE[m], 2) for m in DIALS},
            "DIAL_Q": {m: int(DIAL_Q[m]) for m in DIALS},
            "hist_adopt_n": res["d1_n"],
            "metered_ws_n": res["d2_n_ws"],
            "metered_months": res["d2_n_months"],
            "metered_rows": res["d2_n_ws"] * res["d2_n_months"],
            "final_spells_n": res["d3_n_spells"],
            "bench_final_n": 2400,
        },
        "diagnostics_constants": {
            "kink_band_halfwidth": 45,
            "pde_nz": 201,
            "pde_nt": 240,
            "pde_fine_nz": 301,
            "pde_fine_nt": 360,
            "million_divisor": 1000000,
            "trim_abs": 3.2,
            "trim_sd_approx": 2.55,
            "l2_penalty": 0.05,
            "trim_pct": 0.5,
            "tau_trim_pct": 99.5,
            "window_14m": 14,
            "quad_nodes_16": 16,
            "quad_nodes_24": 24,
        },
        "R1_adopters_low": {"Dial-160": A_g["Dial-160"], "Dial-240": A_g["Dial-240"]},
        "R2_adopters_high": {"Dial-320": A_g["Dial-320"], "Dial-400": A_g["Dial-400"]},
        "R3_upgrade_low": {"Dial-160": P_g["Dial-160"], "Dial-240": P_g["Dial-240"]},
        "R4_upgrade_high": {"Dial-320": P_g["Dial-320"], "Dial-400": P_g["Dial-400"]},
        "R5_multiplier_low": {"Dial-160": M_g["Dial-160"], "Dial-240": M_g["Dial-240"]},
        "R6_multiplier_high": {"Dial-320": M_g["Dial-320"], "Dial-400": M_g["Dial-400"]},
        "R7_call": res["winners"]["golden"],
        "step1_adopters": A_g,
        "step1_bands": A_band_r,
        "step1_params": {k: round(v, 4) for k, v in res["s1_gold"].items() if k != "nll"},
        "step1_hessian_min_eig": round(res["s1_eig_min"], 2),
        "step1_hurried_bivprobit": {m: int(round(res["A_hurried"][m])) for m in DIALS},
        "step1_rigorous_ivprobit": {m: int(round(res["A_rigorous"][m])) for m in DIALS},
        "step1_direct_hist": {m: int(round(res["A_direct"][m])) for m in DIALS},
        "step2_upgrade_rate": P_g,
        "step2_upgrade_pct": P_pct,
        "step2_bands": res["P_bands"],
        "step2_bands_pct": P_band_pct,
        "step2_params": {k: round(v, 2) for k, v in res["s2_gold"].items() if k != "nll"},
        "step2_surplus_shift": round(math.sqrt(2.0 * res["s2_gold"]["gamma"] * F_PACK_MONTHLY), 1),
        "step2_hessian_min_eig": round(res["s2_eig_min"], 4),
        "step2_hurried_emp_pct": {m: round(100.0 * res["P_hurried"][m], 2) for m in DIALS},
        "step2_rigorous_rf_pct": {m: round(100.0 * res["P_rigorous"][m], 2) for m in DIALS},
        "step3_multiplier": M_g,
        "step3_bands": M_band_r,
        "step3_params": {k: round(v, 5) for k, v in res["s3_gold"].items()},
        "step3_z0_obs": {m: round(v, 4) for m, v in res["z0_obs"].items()},
        "step3_hurried_flat_nrr": {m: round(res["M_hurried"][m], 4) for m in DIALS},
        "step3_rigorous_ctmc": {m: round(res["M_rigorous"][m], 4) for m in DIALS},
        "step3_onesided_ig": {m: round(res["M_ofs"][m], 4) for m in DIALS},
        "combine_margin_cad_m": V_g,
        "combine_lead_over_runner_up_cad_m": V_margin_gap,
        "routes_margin_cad_m": {
            k: {m: round(vm[m], 3) for m in DIALS}
            for k, vm in res["V_routes"].items()
        },
        "valid_route_examples": {
            "s1_gl24_dial240": int(round(res["A_variants"]["tamer_gl24"]["Dial-240"])),
            "s1_l2_dial240": int(round(res["A_variants"]["tamer_l2_ridge"]["Dial-240"])),
            "s1_trim_dial240": int(round(res["A_variants"]["tamer_trim_abs32"]["Dial-240"])),
            "s1_hist_covs_dial240": int(round(res["A_variants"]["tamer_hist_covs"]["Dial-240"])),
            "s2_twostep_dial240_pct": round(100.0 * res["P_variants"]["bh_two_step_eps"]["Dial-240"], 2),
            "s2_trim_dial240_pct": round(100.0 * res["P_variants"]["bh_trim_05pct"]["Dial-240"], 2),
            "s2_14m_dial240_pct": round(100.0 * res["P_variants"]["bh_14m_window"]["Dial-240"], 2),
            "s3_fine_pde_dial240": round(res["M_variants"]["pde_301x360"]["Dial-240"], 4),
            "s3_median_jump_dial240": round(res["M_variants"]["ss_median_jump"]["Dial-240"], 4),
            "s3_tau_trim_dial240": round(res["M_variants"]["ss_995_tau_trim"]["Dial-240"], 4),
        },
        "refutations": {
            "emp_x2_lift": round(res["refutations"]["emp_x2_lift"], 4),
            "emp_x2_lift_pp": round(100.0 * res["refutations"]["emp_x2_lift"], 2),
            "gold_x2_lift": round(res["refutations"]["gold_x2_lift"], 4),
            "gold_x2_lift_pp": round(100.0 * res["refutations"]["gold_x2_lift"], 2),
            "bv_x2_lift": round(res["refutations"]["bv_x2_lift"], 4),
            "bv_x2_lift_pp": round(100.0 * res["refutations"]["bv_x2_lift"], 2),
            "ll_gap_s1": round(res["refutations"]["ll_gap_s1"], 1),
            "emp_kink_share": round(res["refutations"]["emp_kink_share"], 4),
            "emp_kink_pct": round(100.0 * res["refutations"]["emp_kink_share"], 2),
            "gauss_kink_share": round(res["refutations"]["gauss_kink_share"], 4),
            "gauss_kink_pct": round(100.0 * res["refutations"]["gauss_kink_share"], 2),
            "kink_excess_ratio": round(res["refutations"]["emp_kink_share"] / res["refutations"]["gauss_kink_share"], 1),
            "rf_gam": round(res["refutations"]["rf_gam"], 1),
            "bh_gam": round(res["refutations"]["bh_gam"], 1),
            "attenuation_ratio": round(res["refutations"]["bh_gam"] / res["refutations"]["rf_gam"], 1),
            "emp_cv3": round(res["refutations"]["emp_cv3"], 4),
            "brownian_cv3": round(res["refutations"]["brownian_cv3"], 4),
            "ctmc_cv3": 1.0,
        },
    }
    with open(os.path.join(out_gen_dir, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "FY2027 active dual-team adopters under decoupled Ops allowance dial", "hard": True, "share": 25.0},
            "Step2": {"title": "FY2027 paid Unlimited Automation Pack upgrade conversion rates", "hard": True, "share": 25.0},
            "Step3": {"title": "FY2027 paid-year billed-seat expansion multipliers from dial entry utilization", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Step 1 lower-tier dual-team adopters",
                "graded_as": "Ask 1 (Step 1)",
                "step": "Step1",
                "figure": "R1_adopters_low",
                "depends": [],
                "golden": {"Dial-160": A_g["Dial-160"], "Dial-240": A_g["Dial-240"]},
                "bands": {"Dial-160": A_band_r["Dial-160"], "Dial-240": A_band_r["Dial-240"]},
                "precedent": ["L28"],
                "passes": {
                    "quick": {"Dial-160": int(round(res["A_direct"]["Dial-160"])), "Dial-240": int(round(res["A_direct"]["Dial-240"]))},
                    "careful": {"Dial-160": int(round(res["A_hurried"]["Dial-160"])), "Dial-240": int(round(res["A_hurried"]["Dial-240"]))},
                    "thorough": {"Dial-160": A_g["Dial-160"], "Dial-240": A_g["Dial-240"]},
                },
            },
            {
                "id": "R2",
                "name": "Step 1 upper-tier dual-team adopters",
                "graded_as": "Ask 1 (Step 1)",
                "step": "Step1",
                "figure": "R2_adopters_high",
                "depends": ["R1"],
                "golden": {"Dial-320": A_g["Dial-320"], "Dial-400": A_g["Dial-400"]},
                "bands": {"Dial-320": A_band_r["Dial-320"], "Dial-400": A_band_r["Dial-400"]},
                "precedent": ["L28"],
                "passes": {
                    "quick": {"Dial-320": int(round(res["A_direct"]["Dial-320"])), "Dial-400": int(round(res["A_direct"]["Dial-400"]))},
                    "careful": {"Dial-320": int(round(res["A_hurried"]["Dial-320"])), "Dial-400": int(round(res["A_hurried"]["Dial-400"]))},
                    "thorough": {"Dial-320": A_g["Dial-320"], "Dial-400": A_g["Dial-400"]},
                },
            },
            {
                "id": "R3",
                "name": "Step 2 lower-tier flat-pack upgrade rates",
                "graded_as": "Ask 2 (Step 2)",
                "step": "Step2",
                "figure": "R3_upgrade_low",
                "depends": [],
                "golden": {"Dial-160": P_g["Dial-160"], "Dial-240": P_g["Dial-240"]},
                "bands": {"Dial-160": res["P_bands"]["Dial-160"], "Dial-240": res["P_bands"]["Dial-240"]},
                "precedent": ["L08", "N35"],
                "passes": {
                    "quick": {"Dial-160": round(res["P_hurried"]["Dial-160"], 4), "Dial-240": round(res["P_hurried"]["Dial-240"], 4)},
                    "careful": {"Dial-160": round(res["P_rigorous"]["Dial-160"], 4), "Dial-240": round(res["P_rigorous"]["Dial-240"], 4)},
                    "thorough": {"Dial-160": P_g["Dial-160"], "Dial-240": P_g["Dial-240"]},
                },
            },
            {
                "id": "R4",
                "name": "Step 2 upper-tier flat-pack upgrade rates",
                "graded_as": "Ask 2 (Step 2)",
                "step": "Step2",
                "figure": "R4_upgrade_high",
                "depends": ["R3"],
                "golden": {"Dial-320": P_g["Dial-320"], "Dial-400": P_g["Dial-400"]},
                "bands": {"Dial-320": res["P_bands"]["Dial-320"], "Dial-400": res["P_bands"]["Dial-400"]},
                "precedent": ["L08", "N35"],
                "passes": {
                    "quick": {"Dial-320": round(res["P_hurried"]["Dial-320"], 4), "Dial-400": round(res["P_hurried"]["Dial-400"], 4)},
                    "careful": {"Dial-320": round(res["P_rigorous"]["Dial-320"], 4), "Dial-400": round(res["P_rigorous"]["Dial-400"], 4)},
                    "thorough": {"Dial-320": P_g["Dial-320"], "Dial-400": P_g["Dial-400"]},
                },
            },
            {
                "id": "R5",
                "name": "Step 3 lower-tier seat expansion multipliers",
                "graded_as": "Ask 3 (Step 3)",
                "step": "Step3",
                "figure": "R5_multiplier_low",
                "depends": [],
                "golden": {"Dial-160": M_g["Dial-160"], "Dial-240": M_g["Dial-240"]},
                "bands": {"Dial-160": res["M_bands"]["Dial-160"], "Dial-240": res["M_bands"]["Dial-240"]},
                "precedent": ["L01", "N01"],
                "passes": {
                    "quick": {"Dial-160": round(res["M_hurried"]["Dial-160"], 4), "Dial-240": round(res["M_hurried"]["Dial-240"], 4)},
                    "careful": {"Dial-160": M_g["Dial-160"], "Dial-240": M_g["Dial-240"]},
                    "thorough": {"Dial-160": M_g["Dial-160"], "Dial-240": M_g["Dial-240"]},
                },
            },
            {
                "id": "R6",
                "name": "Step 3 upper-tier seat expansion multipliers",
                "graded_as": "Ask 3 (Step 3)",
                "step": "Step3",
                "figure": "R6_multiplier_high",
                "depends": ["R5"],
                "golden": {"Dial-320": M_g["Dial-320"], "Dial-400": M_g["Dial-400"]},
                "bands": {"Dial-320": res["M_bands"]["Dial-320"], "Dial-400": res["M_bands"]["Dial-400"]},
                "precedent": ["L01", "N01"],
                "passes": {
                    "quick": {"Dial-320": round(res["M_hurried"]["Dial-320"], 4), "Dial-400": round(res["M_hurried"]["Dial-400"], 4)},
                    "careful": {"Dial-320": M_g["Dial-320"], "Dial-400": M_g["Dial-400"]},
                    "thorough": {"Dial-320": M_g["Dial-320"], "Dial-400": M_g["Dial-400"]},
                },
            },
            {
                "id": "R7",
                "name": "Optimal FY2027 allowance dial call (Dial-240)",
                "graded_as": "Recommendation",
                "figure": "R7_call",
                "depends": ["R1", "R2", "R3", "R4", "R5", "R6"],
                "golden": res["winners"]["golden"],
                "precedent": ["L11", "N24"],
                "passes": {
                    "quick": res["winners"]["direct"],
                    "careful": res["winners"]["drop_s1_s2"],
                    "thorough": res["winners"]["golden"],
                },
            },
        ],
        "hints": [
            {
                "sentence": "Product Ops and Data Engineering make simultaneous complementary adoption decisions with correlated workspace shocks and multiple equilibria, so lifting Data Engineering to 600 cascades into Product Ops.",
                "rescues": ["R1", "R2"],
            },
            {
                "sentence": "Monthly metered runs are observed with execution noise over a kinked two-block tariff, so latent unconstrained demand and elasticity must be inverted from the two-error panel likelihood before scoring rational flat-pack upgrade surplus.",
                "rescues": ["R3", "R4"],
            },
            {
                "sentence": "Contracted seat amendments follow a two-sided (S, s) inaction band driven by unobserved drifted Brownian utilization, so FY2027 seat expansion from each dial's entry utilization must be propagated through the 12-month renewal PDE.",
                "rescues": ["R5", "R6"],
            },
        ],
        "routes": [
            {"name": "Golden (Tamer 4-region MLE + Burtless-Hausman smeared-kink MLE + Two-sided (S, s) renewal PDE)", "answer": res["winners"]["golden"], "golden": True},
            {"name": "Reflex route (Bivariate Probit + raw exceedance + flat historical NRR)", "answer": res["winners"]["reflex"]},
            {"name": "Rigorous standard route (Rivers-Vuong IV-Probit + variance-stripped RF panel + CTMC)", "answer": res["winners"]["rigorous"]},
            {"name": "Generous over-corrected route (naive endogenous probit + 2.4x gamma + linear z0 scaling)", "answer": res["winners"]["generous"]},
            {"name": "Cutoff route (direct adoption + R_bar > q+60 + flat NRR)", "answer": res["winners"]["cutoff"]},
        ],
        "factorial": {
            "profile": "pairs",
            "golden_answer": res["winners"]["golden"],
            "reflex_route": {"answer": res["winners"]["drop_s1_s2"]},
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": res["winners"]["drop_s1_s2"]},
                {"steps": ["Step1", "Step3"], "answer": res["winners"]["drop_s1_s3"]},
                {"steps": ["Step2", "Step3"], "answer": res["winners"]["drop_s2_s3"]},
            ],
            "judgments": [
                {
                    "id": "S1",
                    "name": "Simultaneous binary strategic-complementarity adoption equilibrium",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L28", "N30"],
                    "dropped": {"answer": res["winners"]["drop_s1"], "results_moved": ["R1", "R2"]},
                    "alone": {"answer": res["winners"]["drop_s2_s3"], "results_rescued": ["R1", "R2"]},
                },
                {
                    "id": "S2",
                    "name": "Two-error smeared-kink metered-tariff surplus inversion",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L08", "N35"],
                    "dropped": {"answer": res["winners"]["drop_s2"], "results_moved": ["R3", "R4"]},
                    "alone": {"answer": res["winners"]["drop_s1_s3"], "results_rescued": ["R3", "R4"]},
                },
                {
                    "id": "S3",
                    "name": "Two-sided (S, s) drifted Brownian seat-expansion renewal PDE",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L01", "N01"],
                    "dropped": {"answer": res["winners"]["drop_s3"], "results_moved": ["R5", "R6"]},
                    "alone": {"answer": res["winners"]["drop_s1_s2"], "results_rescued": ["R5", "R6"]},
                },
                {
                    "id": "J4",
                    "name": "Rate-card cadence/FX normalization and active-over-superseded restatement filtering",
                    "kind": "reflex",
                    "precedent": ["R105"],
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": res["winners"]["golden"],
            "golden_family": [
                {"name": b["name"], "answer": b["winner"]} for b in res["battery"]
            ],
            "shortcuts": [
                {"name": "Reflex route", "answer": res["winners"]["reflex"]},
                {"name": "Rigorous standard route", "answer": res["winners"]["rigorous"]},
                {"name": "Generous over-corrected route", "answer": res["winners"]["generous"]},
                {"name": "Pair S1+S2 lost", "answer": res["winners"]["drop_s1_s2"]},
                {"name": "Pair S1+S3 lost", "answer": res["winners"]["drop_s1_s3"]},
                {"name": "Pair S2+S3 lost", "answer": res["winners"]["drop_s2_s3"]},
            ],
            "perturbations": [
                {"input": lbl, "answer": ans} for lbl, ans in res["perturbations"]
            ],
        },
    }
    with open(os.path.join(out_gen_dir, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
    return figures, effort


def write_goldens(res, figures, golden_dir):
    if os.path.exists(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    csv_path = os.path.join(golden_dir, "fy2027_allowance_dial_forecast.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "dial_tier",
            "monthly_ops_allowance",
            "forecasted_dual_team_adopters",
            "paid_upgrade_conversion_rate",
            "paid_year_seat_expansion_multiplier",
            "annual_free_compute_cost_cad",
            "forecasted_net_margin_cad_m",
            "recommended_tier",
        ])
        for m in DIALS:
            w.writerow([
                m,
                int(DIAL_Q[m]),
                figures["step1_adopters"][m],
                f"{figures['step2_upgrade_rate'][m]:.4f}",
                f"{figures['step3_multiplier'][m]:.4f}",
                f"{C_FREE[m]:.2f}",
                f"{figures['combine_margin_cad_m'][m]:.3f}",
                "Yes" if m == figures["call"] else "No",
            ])

    xlsx_path = os.path.join(golden_dir, "fy2027_canvas_automate_rollout_model.xlsx")
    wb = openpyxl.Workbook()
    title_font = Font(name="Calibri", size=14, bold=True, color="1B365D")
    sub_font = Font(name="Calibri", size=10, italic=True, color="4A5568")
    sec_font = Font(name="Calibri", size=11, bold=True, color="1B365D")
    rec_fill = PatternFill("solid", fgColor="E6F4EA")
    rec_font = Font(name="Calibri", size=10.5, bold=True, color="137333")
    note_font = Font(name="Calibri", size=9.5, color="374151")
    bold_font = Font(name="Calibri", size=10, bold=True, color="1A202C")
    thin = Side(style="thin", color="D0D7DE")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Sheet 1: Executive_Summary
    ws_ex = wb.active
    ws_ex.title = "Executive_Summary"
    ws_ex["A1"] = "Canvas Automate FY2027 Launch Review: Set Product Ops Allowance at Dial-240"
    ws_ex["A1"].font = title_font
    ws_ex["A2"] = "Vervain Collaborative Cloud Inc. | Planning Snapshot: 2026-12-31 | Currency: CAD | Population: 10,000 eligible multi-department workspaces"
    ws_ex["A2"].font = sub_font
    ws_ex.merge_cells("A4:H4")
    ws_ex["A4"] = "Recommendation: Set the FY2027 Product Ops free-tier monthly allowance for Canvas Automate at Dial-240 (240 runs/month), rejecting Dial-160, Dial-320, and Dial-400."
    ws_ex["A4"].font = rec_font
    ws_ex["A4"].fill = rec_fill
    ws_ex["A4"].alignment = Alignment(vertical="center")
    ws_ex.row_dimensions[4].height = 24

    ws_ex["A6"] = "Committed FY2027 Tier Forecast Summary (Linked to Rollout_Margin_Model)"
    ws_ex["A6"].font = sec_font
    headers_ex = [
        "Candidate Tier", "Product Ops Cap (runs/mo)", "Active Dual-Team Adopters",
        "Flat-Pack Upgrade Rate", "Paid-Year Seat Multiplier", "Free Compute Cost (CAD/adopter-yr)",
        "Net Margin (CAD M)", "Decision",
    ]
    for c, h in enumerate(headers_ex, start=1):
        ws_ex.cell(row=7, column=c, value=h)
    _style_header_row(ws_ex, 7, 8)
    for idx, m in enumerate(DIALS, start=8):
        rm_row = idx - 2
        ws_ex.cell(row=idx, column=1, value=f"=Rollout_Margin_Model!A{rm_row}")
        ws_ex.cell(row=idx, column=2, value=f"=Rollout_Margin_Model!B{rm_row}")
        ws_ex.cell(row=idx, column=3, value=f"=Rollout_Margin_Model!C{rm_row}")
        ws_ex.cell(row=idx, column=4, value=f"=Rollout_Margin_Model!D{rm_row}")
        ws_ex.cell(row=idx, column=5, value=f"=Rollout_Margin_Model!E{rm_row}")
        ws_ex.cell(row=idx, column=6, value=f"=Rollout_Margin_Model!G{rm_row}")
        ws_ex.cell(row=idx, column=7, value=f"=Rollout_Margin_Model!I{rm_row}")
        ws_ex.cell(row=idx, column=8, value=f'=IF(G{idx}=MAX($G$8:$G$11),"Recommended","Reject")')
        fmts = [None, "#,##0", "#,##0", "0.00%", "0.0000\"x\"", "0.00", "0.000", None]
        for c in range(1, 9):
            cell = ws_ex.cell(row=idx, column=c)
            cell.border = cell_border
            if fmts[c - 1]:
                cell.number_format = fmts[c - 1]
            if m == "Dial-240":
                cell.fill = rec_fill
                cell.font = bold_font

    ws_ex["A13"] = "Key Governance Notes and Definitions"
    ws_ex["A13"].font = sec_font
    notes = [
        "1. Population and Horizon: 10,000 eligible multi-department enterprise workspaces on fy2027_target_workspace_roster.csv, evaluated across the 12-month FY2027 accrual year (as-of 2026-12-31).",
        "2. Decoupled Departmental Cap: Data Engineering receives a fixed 600 runs/month enterprise CI tier across all four candidates; the chosen dial q governs Product Ops exclusively.",
        "3. Commercial Upgrade Rule: Active dual-team adopters convert to the CAD 150/month Unlimited Automation Pack when monthly willingness-to-pay consumer surplus above q exceeds CAD 150.",
        "4. Normalization and Exclusions: Annual legacy allowances converted to monthly runs and USD overage tariffs converted at 1.36 CAD/USD; superseded mid-quarter seat amendments and audit entries excluded; SSO latency and support SLA rollups sit outside product economics.",
        "5. Rounding Convention: Adopters reported to whole workspaces, conversion rates to 2 decimal percentages (4 decimals in CSV), seat multipliers to 4 decimals, and net margins to 3 decimals (CAD millions); live formulas compute from full-precision model outputs.",
    ]
    for off, txt in enumerate(notes, start=14):
        ws_ex.cell(row=off, column=1, value=txt).font = note_font

    chart_ex = BarChart()
    chart_ex.type = "col"
    chart_ex.style = 10
    chart_ex.title = "Dial-240 Leads FY2027 Net Incremental Recurring Margin (CAD M)"
    chart_ex.y_axis.title = "Net Margin (CAD Millions)"
    chart_ex.x_axis.title = "Candidate Product Ops Allowance Tier"
    chart_ex.legend = None
    data_ref = Reference(ws_ex, min_col=7, min_row=7, max_row=11)
    cats_ref = Reference(ws_ex, min_col=1, min_row=8, max_row=11)
    chart_ex.add_data(data_ref, titles_from_data=True)
    chart_ex.set_categories(cats_ref)
    chart_ex.width = 16
    chart_ex.height = 9.5
    ws_ex.add_chart(chart_ex, "A20")
    ws_ex.freeze_panes = "A8"
    _autofit_columns(ws_ex, min_w=14, max_w=34)

    # Sheet 2: Dual_Team_Adoption
    ws_s1 = wb.create_sheet("Dual_Team_Adoption")
    ws_s1["A1"] = "FY2027 Active Dual-Team Adopters Under Decoupled Product Ops Caps"
    ws_s1["A1"].font = title_font
    ws_s1["A2"] = "Source: dept_adoption_rollout_history.tsv (12,000 historical workspaces), ops_connector_profiles.csv, eng_ci_telemetry.ndjson, fy2027_target_workspace_roster.csv"
    ws_s1["A2"].font = sub_font

    ws_s1["A4"] = "Committed FY2027 Dual-Team Adoption Forecasts (Data Engineering Fixed at 600 runs/mo)"
    ws_s1["A4"].font = sec_font
    for c, h in enumerate(["Candidate Tier", "Product Ops Cap", "Forecasted Adopters", "Band Low", "Band High", "Bivariate Probit Benchmark", "Historical Unified Rate"], start=1):
        ws_s1.cell(row=5, column=c, value=h)
    _style_header_row(ws_s1, 5, 7)
    for idx, m in enumerate(DIALS, start=6):
        ws_s1.cell(row=idx, column=1, value=m)
        ws_s1.cell(row=idx, column=2, value=int(DIAL_Q[m])).number_format = "#,##0"
        ws_s1.cell(row=idx, column=3, value=round(res["A_gold"][m], 2)).number_format = "#,##0"
        ws_s1.cell(row=idx, column=4, value=figures["step1_bands"][m][0]).number_format = "#,##0"
        ws_s1.cell(row=idx, column=5, value=figures["step1_bands"][m][1]).number_format = "#,##0"
        ws_s1.cell(row=idx, column=6, value=figures["step1_hurried_bivprobit"][m]).number_format = "#,##0"
        ws_s1.cell(row=idx, column=7, value=figures["step1_direct_hist"][m]).number_format = "#,##0"
        for c in range(1, 8):
            ws_s1.cell(row=idx, column=c).border = cell_border

    ws_s1["A12"] = "Estimated Simultaneous Binary-Game Parameters (10-Parameter Four-Region MLE)"
    ws_s1["A12"].font = sec_font
    for c, h in enumerate(["Parameter", "Estimate", "Economic Meaning"], start=1):
        ws_s1.cell(row=13, column=c, value=h)
    _style_header_row(ws_s1, 13, 3)
    s1p = res["s1_gold"]
    p1_rows = [
        ("b10 (Ops intercept)", s1p["b10"], "Baseline Product Ops latent adoption utility at 200-run reference cap"),
        ("b11 (Ops CRM readiness)", s1p["b11"], "Marginal effect of Product Ops CRM readiness score on Ops adoption"),
        ("g1 (Ops log-quota slope)", s1p["g1"], "Sensitivity of Product Ops adoption to log(q_ops / 200)"),
        ("b20 (Eng intercept)", s1p["b20"], "Baseline Data Engineering latent adoption utility at 200-run reference cap"),
        ("b21 (Eng CI repo index)", s1p["b21"], "Marginal effect of Data Engineering CI workload index on Eng adoption"),
        ("g2 (Eng log-quota slope)", s1p["g2"], "Sensitivity of Data Engineering adoption to log(q_eng / 200)"),
        ("d1 (Eng -> Ops spillover)", s1p["d1"], "Strategic adoption lift for Product Ops when Data Engineering is active"),
        ("d2 (Ops -> Eng spillover)", s1p["d2"], "Strategic adoption lift for Data Engineering when Product Ops is active"),
        ("rho (Workspace correlation)", s1p["rho"], "Unobserved workspace IT-readiness error correlation"),
        ("lam (High-eq selection)", s1p["lam"], "Equilibrium selection probability for (1,1) inside multiple-equilibria region"),
    ]
    for r_i, (nm, val, desc) in enumerate(p1_rows, start=14):
        ws_s1.cell(row=r_i, column=1, value=nm).border = cell_border
        c2 = ws_s1.cell(row=r_i, column=2, value=round(val, 4))
        c2.number_format = "0.0000"
        c2.border = cell_border
        ws_s1.cell(row=r_i, column=3, value=desc).border = cell_border

    ws_s1["A26"] = "Historical Cross-Department Spillover Verification (Top vs Bottom Quartile of Data Eng CI Index)"
    ws_s1["A26"].font = sec_font
    ws_s1["A27"] = f"Empirical Product Ops adoption lift: +{figures['refutations']['emp_x2_lift_pp']:.2f} pp | Simultaneous-game prediction: +{figures['refutations']['gold_x2_lift_pp']:.2f} pp | Bivariate Probit prediction: {figures['refutations']['bv_x2_lift_pp']:.2f} pp | Log-likelihood gain: +{figures['refutations']['ll_gap_s1']:.1f}"
    ws_s1["A27"].font = note_font
    ws_s1.freeze_panes = "A6"
    _autofit_columns(ws_s1, min_w=14, max_w=54)

    # Sheet 3: Flat_Pack_Conversion
    ws_s2 = wb.create_sheet("Flat_Pack_Conversion")
    ws_s2["A1"] = "FY2027 Paid Unlimited Automation Pack Upgrade Conversion Rates"
    ws_s2["A1"].font = title_font
    ws_s2["A2"] = "Source: metered_automation_billing.csv (28,800 workspace-months) and legacy_rate_cards.xlsx (1,800 regional contracts normalized to monthly CAD)"
    ws_s2["A2"].font = sub_font

    ws_s2["A4"] = "Committed FY2027 Flat-Pack Conversion Forecasts (CAD 150/month Willingness-to-Pay Rule)"
    ws_s2["A4"].font = sec_font
    for c, h in enumerate(["Candidate Tier", "Product Ops Cap", "Upgrade Conversion Rate", "Band Low", "Band High", "Raw Exceedance Benchmark", "Reduced-Form Panel Benchmark"], start=1):
        ws_s2.cell(row=5, column=c, value=h)
    _style_header_row(ws_s2, 5, 7)
    for idx, m in enumerate(DIALS, start=6):
        ws_s2.cell(row=idx, column=1, value=m)
        ws_s2.cell(row=idx, column=2, value=int(DIAL_Q[m])).number_format = "#,##0"
        ws_s2.cell(row=idx, column=3, value=round(res["P_gold"][m], 6)).number_format = "0.00%"
        ws_s2.cell(row=idx, column=4, value=res["P_bands"][m][0]).number_format = "0.00%"
        ws_s2.cell(row=idx, column=5, value=res["P_bands"][m][1]).number_format = "0.00%"
        ws_s2.cell(row=idx, column=6, value=round(res["P_hurried"][m], 4)).number_format = "0.00%"
        ws_s2.cell(row=idx, column=7, value=round(res["P_rigorous"][m], 4)).number_format = "0.00%"
        for c in range(1, 8):
            ws_s2.cell(row=idx, column=c).border = cell_border

    ws_s2["A12"] = "Estimated Structural Demand Parameters (Three-Piece Two-Error Metered-Tariff MLE)"
    ws_s2["A12"].font = sec_font
    for c, h in enumerate(["Parameter", "Estimate", "Unit / Interpretation"], start=1):
        ws_s2.cell(row=13, column=c, value=h)
    _style_header_row(ws_s2, 13, 3)
    s2p = res["s2_gold"]
    p2_rows = [
        ("mu_eta (Mean unconstrained demand)", s2p["mu_eta"], "runs/month at zero marginal price"),
        ("sig_eta (Between-workspace SD)", s2p["sig_eta"], "runs/month permanent cross-workspace heterogeneity"),
        ("gamma (Linear demand price slope)", s2p["gamma"], "runs/month per CAD 1.00/run marginal price"),
        ("sig_eps (Monthly execution noise SD)", s2p["sig_eps"], "runs/month transitory within-workspace workload noise"),
        ("Surplus threshold shift sqrt(2*gamma*150)", figures["step2_surplus_shift"], "runs/month above q required for CAD 150 flat-pack upgrade"),
    ]
    for r_i, (nm, val, desc) in enumerate(p2_rows, start=14):
        ws_s2.cell(row=r_i, column=1, value=nm).border = cell_border
        c2 = ws_s2.cell(row=r_i, column=2, value=round(val, 2))
        c2.number_format = "#,##0.00"
        c2.border = cell_border
        ws_s2.cell(row=r_i, column=3, value=desc).border = cell_border

    ws_s2["A21"] = "Historical Kink-Band Clustering Verification (|Mean Monthly Runs - Contract Cap| <= 45 runs)"
    ws_s2["A21"].font = sec_font
    ws_s2["A22"] = f"Empirical kink-band workspace share: {figures['refutations']['emp_kink_pct']:.2f}% vs smooth no-kink Gaussian {figures['refutations']['gauss_kink_pct']:.2f}% ({figures['refutations']['kink_excess_ratio']:.1f}x excess); reduced-form panel slope {figures['refutations']['rf_gam']:.1f} vs structural {figures['refutations']['bh_gam']:.1f} ({figures['refutations']['attenuation_ratio']:.1f}x attenuation)."
    ws_s2["A22"].font = note_font
    ws_s2.freeze_panes = "A6"
    _autofit_columns(ws_s2, min_w=14, max_w=54)

    # Sheet 4: Paid_Seat_Expansion
    ws_s3 = wb.create_sheet("Paid_Seat_Expansion")
    ws_s3["A1"] = "FY2027 Paid-Year Billed-Seat Expansion Multipliers (12-Month Accrual Basis)"
    ws_s3["A1"].font = title_font
    ws_s3["A2"] = "Source: paid_seat_amendment_ledger.csv (16,000 active inter-amendment spells) and onboarding_utilization_benchmarks.json (2,400 active audits)"
    ws_s3["A2"].font = sub_font

    ws_s3["A4"] = "Committed FY2027 Paid-Year Seat Expansion Multipliers"
    ws_s3["A4"].font = sec_font
    for c, h in enumerate(["Candidate Tier", "Entry Log-Util Gap z0(q)", "12-Month Seat Multiplier", "Band Low", "Band High", "Flat Historical NRR Benchmark", "Memoryless CTMC Benchmark"], start=1):
        ws_s3.cell(row=5, column=c, value=h)
    _style_header_row(ws_s3, 5, 7)
    for idx, m in enumerate(DIALS, start=6):
        ws_s3.cell(row=idx, column=1, value=m)
        ws_s3.cell(row=idx, column=2, value=round(res["z0_obs"][m], 4)).number_format = "+0.0000;-0.0000;0.0000"
        ws_s3.cell(row=idx, column=3, value=round(res["M_gold"][m], 6)).number_format = "0.0000\"x\""
        ws_s3.cell(row=idx, column=4, value=res["M_bands"][m][0]).number_format = "0.0000\"x\""
        ws_s3.cell(row=idx, column=5, value=res["M_bands"][m][1]).number_format = "0.0000\"x\""
        ws_s3.cell(row=idx, column=6, value=round(res["M_hurried"][m], 4)).number_format = "0.0000\"x\""
        ws_s3.cell(row=idx, column=7, value=round(res["M_rigorous"][m], 4)).number_format = "0.0000\"x\""
        for c in range(1, 8):
            ws_s3.cell(row=idx, column=c).border = cell_border

    ws_s3["A12"] = "Inverted Two-Sided Seat-Amendment Band and Utilization Dynamics"
    ws_s3["A12"].font = sec_font
    for c, h in enumerate(["Parameter", "Estimate", "Unit / Interpretation"], start=1):
        ws_s3.cell(row=13, column=c, value=h)
    _style_header_row(ws_s3, 13, 3)
    s3p = res["s3_gold"]
    p3_rows = [
        ("Delta_U (Upper expansion trigger)", s3p["delta_u"], "log seat-pack step on expansion amendments"),
        ("Delta_L (Lower contraction trigger)", s3p["delta_l"], "log seat-pack step on contraction amendments"),
        ("p_U (Expansion share)", s3p["p_u"], "fraction of active amendments that are expansions"),
        ("E[tau] (Mean inter-amendment spell)", s3p["mean_tau"], "months between consecutive seat amendments"),
        ("mu (Monthly log-utilization drift)", s3p["mu"], "log utilization units per month"),
        ("sigma (Monthly utilization volatility)", s3p["sigma"], "log utilization units per sqrt(month)"),
    ]
    for r_i, (nm, val, desc) in enumerate(p3_rows, start=14):
        ws_s3.cell(row=r_i, column=1, value=nm).border = cell_border
        c2 = ws_s3.cell(row=r_i, column=2, value=round(val, 5))
        c2.number_format = "0.00000"
        c2.border = cell_border
        ws_s3.cell(row=r_i, column=3, value=desc).border = cell_border

    ws_s3["A22"] = "Historical Inter-Amendment Waiting-Time Shape Verification"
    ws_s3["A22"].font = sec_font
    ws_s3["A23"] = f"Empirical waiting-time CV(tau): {figures['refutations']['emp_cv3']:.4f} | Two-sided Brownian zero-free-parameter prediction: {figures['refutations']['brownian_cv3']:.4f} | Memoryless exponential CTMC: 1.0000."
    ws_s3["A23"].font = note_font
    ws_s3.freeze_panes = "A6"
    _autofit_columns(ws_s3, min_w=14, max_w=54)

    # Sheet 5: Rollout_Margin_Model
    ws_rm = wb.create_sheet("Rollout_Margin_Model")
    ws_rm["A1"] = "FY2027 Canvas Automate Net Incremental Recurring Margin Engine"
    ws_rm["A1"].font = title_font
    ws_rm["A2"] = "Live formula model assembling V(q) = A_2027(q) * [p_pay(q) * 1,800 * M_exp(q) - 0.40 * q] / 1,000,000"
    ws_rm["A2"].font = sub_font

    ws_rm["A3"] = "Base Annual Pack ARPA (CAD)"
    ws_rm["B3"] = ARPA_BASE
    ws_rm["B3"].number_format = "#,##0.00"
    ws_rm["D3"] = "Free Compute Rate (CAD/run-yr)"
    ws_rm["E3"] = 0.40
    ws_rm["E3"].number_format = "0.00"

    headers_rm = [
        "Candidate Tier", "Product Ops Cap (q)", "Active Adopters A_2027(q)",
        "Upgrade Rate p_pay(q)", "Seat Multiplier M_exp(q)",
        "Expected Paid Rev / Adopter (CAD)", "Free Compute / Adopter (CAD)",
        "Net Margin / Adopter (CAD)", "Total FY2027 Net Margin (CAD M)",
    ]
    for c, h in enumerate(headers_rm, start=1):
        ws_rm.cell(row=5, column=c, value=h)
    _style_header_row(ws_rm, 5, 9)
    for idx, m in enumerate(DIALS, start=6):
        ws_rm.cell(row=idx, column=1, value=m)
        ws_rm.cell(row=idx, column=2, value=int(DIAL_Q[m])).number_format = "#,##0"
        ws_rm.cell(row=idx, column=3, value=f"=Dual_Team_Adoption!C{idx}").number_format = "#,##0"
        ws_rm.cell(row=idx, column=4, value=f"=Flat_Pack_Conversion!C{idx}").number_format = "0.00%"
        ws_rm.cell(row=idx, column=5, value=f"=Paid_Seat_Expansion!C{idx}").number_format = "0.0000\"x\""
        ws_rm.cell(row=idx, column=6, value=f"=D{idx}*$B$3*E{idx}").number_format = "#,##0.00"
        ws_rm.cell(row=idx, column=7, value=f"=$E$3*B{idx}").number_format = "#,##0.00"
        ws_rm.cell(row=idx, column=8, value=f"=F{idx}-G{idx}").number_format = "#,##0.00"
        ws_rm.cell(row=idx, column=9, value=f"=C{idx}*H{idx}/1000000").number_format = "0.000"
        for c in range(1, 10):
            cell = ws_rm.cell(row=idx, column=c)
            cell.border = cell_border
            if m == "Dial-240":
                cell.fill = rec_fill
                cell.font = bold_font

    ws_rm["A12"] = "Alternative Modeling Benchmark Comparison (Net Margin, CAD M)"
    ws_rm["A12"].font = sec_font
    for c, h in enumerate(["Modeling Approach", "Dial-160", "Dial-240", "Dial-320", "Dial-400", "Selected Tier"], start=1):
        ws_rm.cell(row=13, column=c, value=h)
    _style_header_row(ws_rm, 13, 6)
    bench_views = [
        ("Structural Forecast (Recommended)", "golden"),
        ("Standard Bivariate Probit + Raw Exceedance + Flat NRR", "reflex"),
        ("IV-Probit + Reduced-Form Panel + Memoryless CTMC", "rigorous"),
    ]
    for r_i, (label, key) in enumerate(bench_views, start=14):
        vm = res["V_routes"][key]
        ws_rm.cell(row=r_i, column=1, value=label).border = cell_border
        for c_i, m in enumerate(DIALS, start=2):
            cell = ws_rm.cell(row=r_i, column=c_i, value=round(vm[m], 3))
            cell.number_format = "0.000"
            cell.border = cell_border
        ws_rm.cell(row=r_i, column=6, value=res["winners"][key]).border = cell_border

    lc = LineChart()
    lc.title = "Net Margin Curve Peaks Sharply at Dial-240 Under Structural Forecasts"
    lc.y_axis.title = "Net Margin (CAD Millions)"
    lc.x_axis.title = "Allowance Tier"
    lc.style = 12
    d_ref = Reference(ws_rm, min_col=2, max_col=5, min_row=13, max_row=16)
    lc.add_data(d_ref, from_rows=True, titles_from_data=True)
    lc.set_categories(Reference(ws_rm, min_col=2, max_col=5, min_row=13, max_row=13))
    lc.width = 16
    lc.height = 9
    ws_rm.add_chart(lc, "A19")
    ws_rm.freeze_panes = "A6"
    _autofit_columns(ws_rm, min_w=14, max_w=46)

    wb.save(xlsx_path)
    g_created = _iso_utc(2027, 1, 4, 15, 12, 0)
    g_modified = _iso_utc(2027, 1, 5, 11, 44, 0)
    postprocess.normalize_ooxml(
        xlsx_path, creator="Kimberly Harvey", last_by="Kimberly Harvey",
        created=_fmt_z(g_created), modified=_fmt_z(g_modified),
        title="FY2027 Canvas Automate Rollout Margin Model",
        excel=True, company=ORG,
    )
    postprocess.own_mtimes(golden_dir, {
        "fy2027_canvas_automate_rollout_model.xlsx": g_modified,
        "fy2027_allowance_dial_forecast.csv": _iso_utc(2027, 1, 5, 14, 20, 18),
    })


def write_metadata(task_dir):
    meta = {
        "task": "task40",
        "domain": "product-analytics",
        "subdomain": "feature-adoption-diffusion-modeling",
        "objective": "forecasting",
        "organization": ORG,
        "as_of": AS_OF,
        "currency": "CAD",
        "decision": "Rank the four candidate FY2027 Product Ops monthly free-tier allowance tiers and select the single tier maximizing forecasted FY2027 net incremental recurring margin.",
        "deliverables": [
            "fy2027_allowance_dial_forecast.csv",
            "fy2027_canvas_automate_rollout_model.xlsx",
        ],
        "distractor_files": [
            "workspace_sso_login_latency.ndjson",
            "support_ticket_sla_rollups.xlsx",
        ],
        "stated_inputs": [
            "10,000", "10000", "160", "240", "320", "400", "600",
            "150", "150.00", "1,800", "1800", "1,800.00", "0.40", "1.36", "380",
            "64", "64.00", "96", "96.00", "128", "128.00", "160.00",
            "12", "1,000,000", "2027", "2026", "2025", "2024", "2022",
        ],
        "field_terms": [
            "Canvas Automate", "Vervain", "Product Ops", "Data Engineering",
            "Unlimited Automation Pack", "allowance_cadence", "currency_code", "record_state",
        ],
        "files": [
            {"name": "FY2027_Canvas_Automate_Commercial_Brief.pdf", "source": "Vervain Product Pricing Policy Archive", "pull_date": "2026-11-19", "license": "Internal Commercial Policy"},
            {"name": "fy2027_workspace_runner_architecture.pdf", "source": "Vervain Cloud Infrastructure Engineering", "pull_date": "2026-12-23", "license": "Internal Engineering Report"},
            {"name": "dept_adoption_rollout_history.tsv", "source": "Vervain Product Analytics Warehouse", "pull_date": "2026-12-14", "license": "Internal Product Telemetry"},
            {"name": "ops_connector_profiles.csv", "source": "Vervain Product Operations CRM Registry", "pull_date": "2026-12-15", "license": "Internal Product Telemetry"},
            {"name": "eng_ci_telemetry.ndjson", "source": "Vervain Cloud Runner CI Telemetry Stream", "pull_date": "2026-12-16", "license": "Internal Product Telemetry"},
            {"name": "fy2027_target_workspace_roster.csv", "source": "Vervain Enterprise Account Eligibility Snapshot", "pull_date": "2026-12-21", "license": "Internal Commercial Roster"},
            {"name": "metered_automation_billing.csv", "source": "Vervain Enterprise Billing Metering Ledger", "pull_date": "2026-12-18", "license": "Internal Billing Extract"},
            {"name": "legacy_rate_cards.xlsx", "source": "Vervain Enterprise Billing Contract Workbook", "pull_date": "2026-12-09", "license": "Internal Commercial Schedule"},
            {"name": "paid_seat_amendment_ledger.csv", "source": "Vervain Revenue Operations Amendment Ledger", "pull_date": "2026-12-19", "license": "Internal Revenue Operations Extract"},
            {"name": "onboarding_utilization_benchmarks.json", "source": "Vervain Revenue Operations Onboarding Audit Export", "pull_date": "2026-12-22", "license": "Internal Revenue Operations Export"},
            {"name": "workspace_sso_login_latency.ndjson", "source": "Vervain Corporate Identity Gateway Logs", "pull_date": "2026-12-28", "license": "Internal IT Operations Telemetry"},
            {"name": "support_ticket_sla_rollups.xlsx", "source": "Vervain Regional Customer Support Operations", "pull_date": "2026-12-12", "license": "Internal Support Reporting"},
        ],
    }
    with open(os.path.join(task_dir, "metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Optional output directory for byte-identical target/ rebuild verification")
    args = ap.parse_args(argv)

    if args.out:
        tdir = os.path.join(os.path.abspath(args.out), "target")
        write_target_pack(tdir)
        return 0

    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")
    write_target_pack(tdir)
    res = compute_all_from_pack(tdir)
    figures, _ = write_figures_and_effort(res, HERE)
    write_goldens(res, figures, gdir)
    write_metadata(TASK_DIR)

    postprocess.zip_folder(tdir, os.path.join(TASK_DIR, "target.zip"), prefix="target/", zone="America/Toronto")
    postprocess.zip_folder(gdir, os.path.join(TASK_DIR, "golden.zip"), prefix="", zone="America/Toronto")

    print(f"BUILT task40 -> winner={figures['call']}, V(Dial-240)=CAD {figures['combine_margin_cad_m']['Dial-240']:.3f}M")
    print("  Step 1 A_2027:", figures["step1_adopters"])
    print("  Step 2 p_pay: ", figures["step2_upgrade_pct"])
    print("  Step 3 M_exp: ", figures["step3_multiplier"])
    print("  Combine V(q): ", figures["combine_margin_cad_m"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
