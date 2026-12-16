#!/usr/bin/env python3
"""Generate the two Word-exported PDFs under task4/target/ via officepdf.build.

1. PEP-2027_platform_expansion_policy.pdf (3 pages): governing standard defining WHAT
   population estimands, eligibility rules, and blueprint authorization rules apply for
   the 2027 KRONOS-7 expansion. Zero asymptotic formulas or estimation method names.
2. kronos7_2025_capacity_review.pdf (2 pages): historical 2025 capacity retrospective
   explicitly marked non-binding background; ranks no 2027 blueprints.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")

sys.path.insert(0, os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))
import officepdf  # noqa: E402


def _styles():
    return {
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14.5, spaceBefore=0, spaceAfter=4, textColor=colors.HexColor("#1E3A5F")),
        "sub": ParagraphStyle("sub", fontName="Helvetica-Oblique", fontSize=9.2, spaceBefore=0, spaceAfter=8, textColor=colors.HexColor("#4A5568")),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=11.0, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#1E3A5F")),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.8, spaceBefore=7, spaceAfter=3, textColor=colors.HexColor("#2D3748")),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.1, spaceBefore=0, spaceAfter=5, textColor=colors.HexColor("#1A202C")),
        "note": ParagraphStyle("note", fontName="Helvetica-Oblique", fontSize=8.4, spaceBefore=2, spaceAfter=5, textColor=colors.HexColor("#4A5568")),
    }


def _build_pep_policy(out_dir):
    st = _styles()
    story = [
        Paragraph("RHEINBOGEN ANALYTICS AG", st["sub"]),
        Paragraph("Platform Expansion Policy PEP-2027 (Rev. 2)", st["title"]),
        Paragraph("Governing Determination Standard for 2027 KRONOS-7 Infrastructure Blueprint Authorization | Effective 1 January 2027 | As-Of Valuation Date: 31 December 2026 | Owner: Priscilla Stadelmann (Basel)", st["sub"]),
        Spacer(1, 4),

        Paragraph("1. Scope, Authority, and Effective Date", st["h1"]),
        Paragraph(
            "<b>1.1 Purpose.</b> This policy establishes the binding quantitative definitions, archive eligibility rules, "
            "and capital authorization criteria governing the selection of one mutually exclusive 2027 KRONOS-7 deployment "
            "blueprint (BP-1 through BP-8) for Rheinbogen Analytics AG ahead of the 1 January 2027 expansion.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 As-Of Valuation and Binding Inputs.</b> All 2027 blueprint determinations shall be evaluated as of "
            "31 December 2026 using exclusively the settled KRONOS-7 telemetry, quarterly account activity, core interaction "
            "graph, and 2027 partner onboarding archives specified in Section 2. Historical operational reviews (including "
            "the 2025 capacity utilization review) and general gateway or software licensing schedules are outside calibration "
            "scope and carry no binding authority for 2027 blueprint selection.",
            st["body"],
        ),
        Paragraph(
            "<b>1.3 Schedule Supersession.</b> The ratified schedule recorded on the Ratified_Nov2026 worksheet of the "
            "2027 deployment blueprint register supersedes the archived Draft_Jul2026 proposal in full. All gate thresholds, "
            "tier labels, and capital budget allocations shall be taken exclusively from Ratified_Nov2026.",
            st["body"],
        ),

        Paragraph("2. Archive Eligibility and Conformation Rules", st["h1"]),
        Paragraph(
            "<b>2.1 Telemetry Scoring Benchmark and Feature Stream.</b> The labeled benchmark extract includes quality-assurance "
            "holdouts and multi-revision refreshes. Only records marked VERIFIED with a non-missing target telemetry score "
            "are eligible; PENDING_QA records shall be excluded. Where multiple rows share the same evaluated account "
            "identifier, only the row carrying the latest revision timestamp shall be retained. The companion production "
            "feature stream supplies unlabeled observations across the identical 460 production telemetry indicators "
            "captured during calendar year 2026.",
            st["body"],
        ),
        Paragraph(
            "<b>2.2 Quarterly Account Activity Panel.</b> Eligible accounts are restricted to records marked PRODUCTION "
            "across the five consecutive quarterly reporting windows from 2025Q4 through 2026Q4. Non-production "
            "PRE_LAUNCH_TRIAL accounts shall be excluded. Where restated quarterly figures exist for the same account "
            "and reporting quarter, only the record carrying the highest posting sequence number shall be retained.",
            st["body"],
        ),
        Paragraph(
            "<b>2.3 Core Partner Interaction Graph and 2027 Onboarding Probes.</b> Core network topology shall be assembled "
            "from undirected links marked ACTIVE; DECOMMISSIONED links shall be excluded. Partner identifiers are "
            "case-insensitive and shall be normalized to uppercase canonical RBA-XXXXX format prior to deduplicating "
            "mirrored undirected edges. Incoming 2027 partners (TRANCHE_1 and TRANCHE_2) are listed in the onboarding "
            "capacity schedule together with their scheduled 2027 production target connectivity; observed onboarding "
            "connections into the core network are restricted to VERIFIED probes, excluding TIMEOUT entries.",
            st["body"],
        ),

        Paragraph("3. Required Population Estimands", st["h1"]),
        Paragraph(
            "<b>3.1 Full-Feature Population Explainable Variance Share and Irreducible Error Floor (Gate_Scale).</b> "
            "Data-scale investment authorizes expansion of KRONOS-7's labeled annotation budget only when the full 460-feature "
            "production vector carries sufficient underlying linear signal. The required population estimands are the "
            "full-feature linear explainable variance share R^2_pop = Var(X^T beta) / Var(Y) and the corresponding irreducible "
            "residual standard deviation sigma_irred = sqrt(Var(Y - X^T beta)) attainable over the production feature "
            "distribution in the limit of unbounded labeled training data. Because labeled calibration records are fewer than "
            "the 460 predictors, finite-sample out-of-sample predictive accuracy of a single regression fit is not the estimand; "
            "the determination requires the underlying population signal share and error floor. Gate_Scale equals R^2_pop.",
            st["body"],
        ),
        Paragraph(
            "<b>3.2 Quarterly Dynamic Activity Feedback Elasticity and Five-Quarter Trajectory (Gate_Load).</b> "
            "Compute-cluster tiering depends on how past quarterly account activity feeds forward into subsequent activity "
            "for the same account, separated from permanent differences in baseline account scale. Across transitions "
            "t in {2026Q1, 2026Q2, 2026Q3, 2026Q4}, each account i has an unobserved permanent baseline scale eta_i &gt; 0 "
            "and conditional expected quarterly activity E[Y_{i,t} | Y_{i,t-1}, ..., Y_{i,0}, eta_i] = eta_i * delta_t * "
            "(Y_{i,t-1} + 1)^gamma, where delta_t &gt; 0 captures arbitrary common quarterly platform multipliers and gamma "
            "is the structural within-account feedback elasticity. No parametric functional form is assumed for the "
            "distribution of eta_i or its relationship with pre-sample activity Y_{i,0}. Given gamma, the five-quarter "
            "cumulative reference trajectory M_5q is defined by starting at mu_0 = 2.0, iterating "
            "mu_h = 2.5 * (mu_{h-1} + 1)^gamma for h = 1, 2, 3, 4, 5, and summing M_5q = mu_1 + mu_2 + mu_3 + mu_4 + mu_5. "
            "Gate_Load equals M_5q.",
            st["body"],
        ),
        Paragraph(
            "<b>3.3 Projected 2027 Internal versus Cross-Tranche Partner Interaction Load (Gate_Fabric).</b> "
            "Network fabric provisioning depends on whether the incoming 2027 partner cohort (all scheduled TRANCHE_1 and "
            "TRANCHE_2 incoming partners) will generate predominantly intra-tranche or cross-tranche traffic once fully "
            "connected. Using the active 2026 core interaction graph to characterize partner interaction structure and each "
            "incoming partner's verified 2026 onboarding probes to identify its behavioral interaction profile, the analysis "
            "shall project the expected 2027 active pairwise link counts scaled to each incoming partner's scheduled 2027 "
            "target connectivity: E_within is the total expected number of active undirected links across all unordered pairs "
            "of incoming partners assigned to the same tranche (TRANCHE_1 with TRANCHE_1 plus TRANCHE_2 with TRANCHE_2), "
            "and E_between is the total expected number of active undirected links across all opposite-tranche pairs "
            "(TRANCHE_1 with TRANCHE_2). Gate_Fabric equals the unrounded ratio E_between / E_within.",
            st["body"],
        ),
        Paragraph(
            "<b>3.4 Empirical Consistency Standard.</b> Each estimate shall be grounded in a specification demonstrably "
            "consistent with the empirical structure of its full settled archive, verified by diagnostic checks internal "
            "to that archive. Estimation choices remain open to the analyst provided the resulting specification satisfies "
            "archive-level empirical consistency.",
            st["body"],
        ),

        PageBreak(),
        Paragraph("4. Technical Gate Classification and Blueprint Authorization", st["h1"]),
        Paragraph(
            "<b>4.1 Gate Boundaries and Precision.</b> Each of the three technical gates is classified independently using "
            "unrounded point estimates with inclusive lower bounds (a value strictly equal to a cutoff steps up to the higher "
            "tier). No cross-gate netting or substitution is permitted.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 1: Ratified PEP-2027 Technical Gate Cutoffs (Ratified_Nov2026)", st["h2"]),
            Table(
                [
                    ["Technical Gate", "Input Estimand", "Lower Tier", "Central Tier", "Upper / Hold Tier"],
                    ["Gate_Scale", "R^2_pop", "DEFERRED (below 0.55)", "AUTHORIZED (0.55 to below 0.90)", "LEAKAGE_HOLD (0.90 or higher)"],
                    ["Gate_Load", "M_5q", "Base-Cluster (below 30.0)", "Elastic-Cluster (30.0 to below 55.0)", "Surge-Cluster (55.0 or higher)"],
                    ["Gate_Fabric", "E_between / E_within", "Intra-Tranche Shards (below 2.50)", "Cross-Tranche Spine (2.50 to below 8.50)", "Strict-Bipartite (8.50 or higher)"],
                ],
                colWidths=[82, 92, 108, 114, 104],
            ),
        ]),
        Spacer(1, 8),
        Paragraph(
            "<b>4.2 Mutually Exclusive Blueprint Authorization Table.</b> Exactly one deployment blueprint shall be authorized "
            "according to the following complete partition of technical gate outcomes. Integrity or topology hold takes "
            "precedence: if Gate_Scale is LEAKAGE_HOLD (R^2_pop at least 0.90) OR Gate_Fabric is Strict-Bipartite "
            "(E_between / E_within at least 8.50), Blueprint BP-8 (Quarantine-Audit-Hold, CHF 3.2M) is mandatory regardless "
            "of Gate_Load. Otherwise, the remaining combinations map uniquely to BP-1 through BP-7 as shown in Table 2.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 2: Ratified 2027 KRONOS-7 Deployment Blueprint Schedule (CHF Millions)", st["h2"]),
            Table(
                [
                    ["Code", "Blueprint Name", "CapEx (CHF M)", "Gate_Scale", "Gate_Load", "Gate_Fabric"],
                    ["BP-1", "Atlas-Spine", "8.4", "AUTHORIZED", "Elastic-Cluster", "Cross-Tranche Spine"],
                    ["BP-2", "Atlas-Shard", "7.6", "AUTHORIZED", "Elastic-Cluster", "Intra-Tranche Shards"],
                    ["BP-3", "Base-Spine", "6.8", "AUTHORIZED", "Base-Cluster", "Spine or Shards (below 8.50)"],
                    ["BP-4", "Surge-Spine", "10.6", "AUTHORIZED", "Surge-Cluster", "Spine or Shards (below 8.50)"],
                    ["BP-5", "Lean-Elastic-Spine", "5.9", "DEFERRED", "Elastic-Cluster", "Spine or Shards (below 8.50)"],
                    ["BP-6", "Lean-Base-Shard", "4.6", "DEFERRED", "Base-Cluster", "Spine or Shards (below 8.50)"],
                    ["BP-7", "Lean-Surge-Shard", "7.8", "DEFERRED", "Surge-Cluster", "Spine or Shards (below 8.50)"],
                    ["BP-8", "Quarantine-Audit-Hold", "3.2", "LEAKAGE_HOLD", "Any Tier", "Strict-Bipartite (either triggers)"],
                ],
                colWidths=[42, 108, 68, 86, 86, 110],
            ),
        ]),
        Spacer(1, 8),
        Paragraph(
            "<b>4.3 Deliverables and Governance Record.</b> Authorization packages submitted for executive review shall "
            "state a single committed blueprint code, name, and CHF capital authorization upfront alongside the three "
            "underlying technical gate classifications, supported by a concise visual summary deck and an audit workbook "
            "reproducing all six required population estimates and gate evaluations.",
            st["body"],
        ),
        Paragraph(
            "Approved by Executive Capacity Allocation Committee, Basel, 24 November 2026. Policy Reference: PEP-2027-R2.",
            st["note"],
        ),
    ]
    out_path = os.path.join(out_dir, "PEP-2027_platform_expansion_policy.pdf")
    officepdf.build(
        out_path,
        story,
        title="Platform Expansion Policy PEP-2027 (Rev. 2)",
        author="Priscilla Stadelmann",
        subject="2027 KRONOS-7 Deployment Blueprint Determination Standard",
        footer="Rheinbogen Analytics AG | PEP-2027 (Rev. 2) | Effective 1 January 2027",
        created=dt.datetime(2026, 11, 18, 9, 20, 0, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 11, 24, 15, 35, 0, tzinfo=dt.timezone.utc),
        producer="LibreOffice 26.2",
        header="Rheinbogen Analytics AG - Policy PEP-2027",
        page_of=True,
    )


def _build_capacity_review_2025(out_dir):
    st = _styles()
    story = [
        Paragraph("RHEINBOGEN ANALYTICS AG", st["sub"]),
        Paragraph("KRONOS-7 Operational Capacity Review - Calendar Year 2025", st["title"]),
        Paragraph("Retrospective Operations Report | Issued 19 February 2026 | Author: Tessa Zollinger (Basel)", st["sub"]),
        Paragraph(
            "Notice of Scope: This document is a historical retrospective of calendar year 2025 infrastructure utilization "
            "under KRONOS-6 and early KRONOS-7 beta deployments. It provides operational context only and carries no "
            "binding authority for subsequent multi-year capital allocation cycles.",
            st["note"],
        ),
        Spacer(1, 4),

        Paragraph("1. 2025 Compute and Storage Utilization Summary", st["h1"]),
        Paragraph(
            "During calendar year 2025, Rheinbogen Analytics AG operated 184 physical compute nodes split between the Basel "
            "primary hall (116 nodes) and the Zurich standby facility (68 nodes). Peak batch scoring utilization averaged "
            "64.2% across Q1-Q3 2025 and rose to 73.8% during November institutional settlement peaks. Storage IOPS remained "
            "within service budgets throughout all four quarters following the May 2025 NVMe tier refresh.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 1: Calendar Year 2025 Quarterly Infrastructure Averages (Historical)", st["h2"]),
            Table(
                [
                    ["Quarter", "Active Nodes", "Mean CPU Util (%)", "Peak Memory (%)", "Archive Storage (TB)", "Availability (%)"],
                    ["2025-Q1", "168", "58.4", "67.1", "412", "99.94"],
                    ["2025-Q2", "174", "62.7", "70.3", "468", "99.96"],
                    ["2025-Q3", "180", "65.9", "72.8", "531", "99.95"],
                    ["2025-Q4", "184", "71.6", "78.4", "609", "99.93"],
                ],
                colWidths=[70, 76, 92, 88, 96, 78],
            ),
        ]),
        Spacer(1, 6),

        Paragraph("2. Legacy Scoring Pipeline and Network Operations", st["h1"]),
        Paragraph(
            "Throughout 2025, the legacy KRONOS-6 scoring engine maintained 112 telemetry indicators across Swiss and DACH "
            "institutional portfolios. Platform engineering scheduled a broader 460-indicator telemetry schema rollout for "
            "early 2026 alongside expanded QA verification pipelines to support institutional reporting growth.",
            st["body"],
        ),
        Paragraph(
            "On the partner interconnect fabric, 2025 message volume grew 28% year-over-year across Basel, Zurich, and "
            "neighboring European participants. Optical backbone utilization stayed below 61% peak across all four quarters, "
            "with scheduled switch hardware deliveries deferred from Q4 2025 into Q1 2026 following supplier lead-time updates.",
            st["body"],
        ),

        PageBreak(),
        Paragraph("3. 2025 Capital Spend Reconciliation (Historical)", st["h1"]),
        Paragraph(
            "Total infrastructure capital expenditure for calendar year 2025 closed at CHF 4.18 million against an approved "
            "envelope of CHF 4.35 million (CHF 0.17 million favorable variance due to deferred switch hardware deliveries "
            "shifted into Q1 2026). Operational software licensing expenses were tracked separately under platform OPEX.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 2: 2025 Capital Expenditure Actuals vs Plan (CHF Millions)", st["h2"]),
            Table(
                [
                    ["Category", "2025 Plan (CHF M)", "2025 Actual (CHF M)", "Variance (CHF M)"],
                    ["Compute Cluster Expansion", "1.85", "1.82", "-0.03"],
                    ["NVMe Storage & Archive Tier", "1.10", "1.14", "+0.04"],
                    ["Interconnect & Optical Switches", "0.95", "0.79", "-0.16"],
                    ["Telemetry Ingestion Tooling", "0.45", "0.43", "-0.02"],
                    ["Total 2025 CapEx", "4.35", "4.18", "-0.17"],
                ],
                colWidths=[190, 100, 110, 100],
            ),
        ]),
        Spacer(1, 8),
        Paragraph(
            "Closing Note: This report closes the calendar year 2025 operational review cycle. Subsequent multi-year "
            "capacity commitments and architecture approvals will be governed separately by the Executive Capacity "
            "Allocation Committee under its forthcoming expansion policy; no historical figures herein carry binding authority.",
            st["note"],
        ),
    ]
    out_path = os.path.join(out_dir, "kronos7_2025_capacity_review.pdf")
    officepdf.build(
        out_path,
        story,
        title="KRONOS-7 Operational Capacity Review - Calendar Year 2025",
        author="Tessa Zollinger",
        subject="Historical 2025 Infrastructure Utilization Retrospective",
        footer="Rheinbogen Analytics AG | 2025 Capacity Review | Historical Background Only",
        created=dt.datetime(2026, 2, 18, 11, 14, 0, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 2, 19, 16, 42, 0, tzinfo=dt.timezone.utc),
        producer="LibreOffice 25.8",
        header="Rheinbogen Analytics AG - 2025 Retrospective",
        page_of=True,
    )


def build_docs(out_dir=TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    _build_pep_policy(out_dir)
    _build_capacity_review_2025(out_dir)
    print(f"docs.py: wrote 2 PDFs under {out_dir}")


if __name__ == "__main__":
    build_docs()
