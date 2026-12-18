#!/usr/bin/env python3
"""task40/generator/build.py -- Unified Coupled SaaS Pack, Goldens, Figures & Effort Builder (v2).

Generates all 17 operational files in task40/target/ from ONE unified coupled database
(`core.build_production_saas_database(seed=4042026)`), loads them back via `load_cut_pack()` to
verify exact end-to-end reproducibility, emits figures.json, effort.json, metadata.json,
builds the golden .docx memo and .xlsx model strictly from figures.json, stamps authentic
per-file mtimes, and cuts byte-identical target.zip and golden.zip.
"""
import csv
import datetime as dt
import hashlib
import json
import math
import os
import shutil
import sys
from collections import defaultdict

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Alderbrook Systems Ltd"
LONDON_TZ = dt.timezone.utc

Q_LABELS = [
    f"{2022 + (q // 4)}-Q{(q % 4) + 1}" for q in range(28)
]
Q_END_DATES = {
    "2024-Q1": "2024-03-31", "2024-Q2": "2024-06-30", "2024-Q3": "2024-09-30", "2024-Q4": "2024-12-31",
    "2025-Q1": "2025-03-31", "2025-Q2": "2025-06-30", "2025-Q3": "2025-09-30", "2025-Q4": "2025-12-31",
    "2026-Q1": "2026-03-31", "2026-Q2": "2026-06-30", "2026-Q3": "2026-09-30", "2026-Q4": "2026-12-31",
}
Q_START_DATES = {
    "2024-Q1": "2024-01-01", "2024-Q2": "2024-04-01", "2024-Q3": "2024-07-01", "2024-Q4": "2024-10-01",
    "2025-Q1": "2025-01-01", "2025-Q2": "2025-04-01", "2025-Q3": "2025-07-01", "2025-Q4": "2025-10-01",
    "2026-Q1": "2026-01-01", "2026-Q2": "2026-04-01", "2026-Q3": "2026-07-01", "2026-Q4": "2026-10-01",
}


def _q_label(q_idx):
    return Q_LABELS[int(q_idx)]


def _sso_hash(group_id):
    return "sso_" + hashlib.sha256(f"alderbrook|{group_id}".encode("utf-8")).hexdigest()[:12]


def _write_csv(path, fieldnames, rows, delimiter=","):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, delimiter=delimiter)
        w.writeheader()
        w.writerows(rows)


def _to_flowables(items):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

    st_h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=13.5, leading=16, spaceBefore=2, spaceAfter=6, textColor=colors.HexColor("#1F3864"))
    st_h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=8, spaceAfter=3, textColor=colors.HexColor("#1F3864"))
    st_p = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, leading=12.2, spaceBefore=1, spaceAfter=4, textColor=colors.HexColor("#111111"))
    st_cell = ParagraphStyle("Cell", fontName="Helvetica", fontSize=8.4, leading=10.5, textColor=colors.HexColor("#111111"))
    st_hdr = ParagraphStyle("CellHdr", fontName="Helvetica-Bold", fontSize=8.4, leading=10.5, textColor=colors.white)

    out = []
    for kind, val in items:
        if kind == "h1":
            out.append(Paragraph(val, st_h1))
        elif kind == "h2":
            out.append(Paragraph(val, st_h2))
        elif kind == "p":
            out.append(Paragraph(val, st_p))
        elif kind == "table":
            rows = []
            for ri, r in enumerate(val):
                st = st_hdr if ri == 0 else st_cell
                rows.append([Paragraph(str(x), st) for x in r])
            tbl = Table(rows)
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3864")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
            ]))
            out.append(Spacer(1, 4))
            out.append(tbl)
            out.append(Spacer(1, 6))
    return out


def _build_documents(target_dir, db):
    """Build the four authentic contract_and_operational_memos documents (zero leaks, zero contests)."""
    # 1. series_c_covenant_and_arr_memo.pdf
    story_cov = [
        ("h1", "Alderbrook Systems Ltd -- Series C Tranche B Covenant &amp; ARR Recognition Memo"),
        ("p", "To: Series C Facility Agent &amp; Executive Commercial Committee  |  From: Anna Thomas (VP Finance &amp; Commercial Planning) and Kirsty Harrison (Enterprise Legal Counsel)  |  Date: 19 November 2026  |  As-of Reporting Baseline: 31 December 2026"),
        ("h2", "1. Series C Tranche B Covenant Milestone and Reporting Equation"),
        ("p", "Under Clause 6.4 of the Alderbrook Systems Ltd Series C Credit &amp; Equity Facility, Tranche B release is triggered in the first FY2027 calendar quarter (2027-Q1 through 2027-Q4) in which quarter-end Recognized Contracted Net Annual Recurring Revenue (Recognized Contracted Net ARR) across the RelayOps subscription book reaches or exceeds GBP 42.00 million (GBP 42.00M). If quarter-end Recognized Contracted Net ARR remains below GBP 42.00M through 2027-Q4, the lender filing must report No FY2027 Trigger."),
        ("p", "All reporting is denominated in GBP as of 31 December 2026 across the active RelayOps subscription base (Enterprise, Growth, and Core). For each forecast quarter q in {2027-Q1, 2027-Q2, 2027-Q3, 2027-Q4}, cumulative quarter-end Recognized Contracted Net ARR is assembled from three components under the facility reporting identity:"),
        ("p", "<b>ARR(q) = B0 * R_net(q) + N_contracted(q)</b>"),
        ("p", "where B0 is the reconciled 31 December 2026 Installed-Base Opening Recurring ARR (GBP millions), R_net(q) is the cumulative ARR-weighted Net Dollar Retention ratio of that reconciled 31 December 2026 installed base through quarter q across all subscription renewal gates occurring on or before quarter q, and N_contracted(q) is cumulative FY2027 Recognized Contracted ARR Additions (GBP millions) from signed new-logo order forms, eligible multi-year ramp step-ups, and qualifying annual API committed-minimum ratchet resets taking effect on or before quarter q."),
        ("h2", "2. Installed-Base Opening ARR (B0) Reconciliation Standards"),
        ("p", "2.1 Parent-Subsidiary Seat-Pool Consolidation. Following the Q2-Q3 2026 migration from Billing v1 to Billing v2, certain corporate groups consolidated subsidiary seats under a single parent Master Subscription Agreement (MSA) pooled seat cap, whereas other multi-entity groups maintained independent standalone subsidiary contracts. Only recurring subscription revenue backed by an independent recurring customer billing obligation and cash remittance counts toward B0. Legacy v1 subsidiary billing records whose seats are already covered under a consolidated parent MSA seat pool with zero separate recurring cash settlement must be excluded from B0 so parent-subsidiary recurring revenue is never double-counted. Standalone subsidiaries operating under separate contracts and settling recurring invoices independently remain in B0."),
        ("p", "2.2 One-Time Platform SLA Outage Credits. One-time SLA service-level credits issued for documented P1 platform reliability incidents (such as the November 2026 cluster routing incident logged by Site Reliability Engineering) reduce cash collections in the quarter issued but do not reduce Contracted Recurring ARR. Recurring credit adjustments reversing duplicated legacy v1 subsidiary invoices reflect non-billable shadow billing rather than active ARR."),
        ("p", "2.3 Partial-Period Expansion Proration Annualization. Partial-period seat-expansion proration invoices covering fewer than a full billing quarter are annualized to recurring ARR on an exact 365-day year basis: annualized stub ARR equals the billed stub amount divided by days covered, multiplied by 365. Full-quarter recurring subscription billings annualize at 4x quarterly recurring charges."),
        ("h2", "3. FY2027 Recognized Contracted ARR Additions (N_contracted) Standards"),
        ("p", "3.1 Bundled Non-Recurring Implementation and Professional Services Fees. Multi-year enterprise order forms frequently bundle one-time implementation, onboarding, or custom integration fees inside headline Total Contract Value (TCV). Under Alderbrook RevOps accounting rules, non-recurring professional services fees are carved out on a standalone-selling-price basis per signed enterprise side-letter amendments before computing annual recurring contract value."),
        ("p", "3.2 Multi-Year Ramp Step-Ups and Unilateral Break Clauses. Scheduled Year-2 and Year-3 contractual ARR ramp step-ups on active multi-year subscriptions count toward N_contracted(q) in their scheduled FY2027 effective quarter only when binding. Where a signed side letter grants the customer a unilateral 90-day convenience break clause prior to the ramp effective date, the ramp step-up is excluded from Recognized Contracted ARR unless the 90-day notice window has already lapsed on or before 31 December 2026 without customer termination notice."),
        ("p", "3.3 Production-Live Provisioning Recognition Trigger. Signed FY2027 new-logo order forms do not enter Recognized Contracted ARR on their nominal contract start date; recurring revenue recognition begins in the calendar quarter in which deployment engineering completes provisioning and the customer workspace reaches provisioned_live status. Forecasted go-live quarters must reflect historical deployment provisioning lead times."),
        ("p", "3.4 Annual Committed-Minimum API Ratchet Resets. Contracts governed by an Annual Committed-Minimum API Ratchet schedule (COMMIT_RATCHET) adjust their contractual monthly API call floor once per year in the contract's FY2027 anniversary quarter under the qualification formula in the Enterprise Order Form Terms Extract. Contracts on flexible overage schedules (FLEX_CAP) generate variable usage fees only and never add to Contracted Recurring ARR."),
        ("h2", "4. Installed-Base Net Dollar Retention (R_net) Basis"),
        ("p", "R_net(q) measures the expected cumulative ARR-weighted retention and post-renewal contract expansion multiplier of the reconciled 31 December 2026 active subscription cohort through the end of FY2027 quarter q. Active contracts whose next scheduled renewal date falls after quarter q carry a multiplier of 1.0000 through quarter q; contracts reaching their scheduled 12-month, 24-month, or 36-month renewal gate on or before quarter q reflect expected renewal survival and post-renewal ARR change at that gate."),
        ("table", [
            ["Covenant Reporting Term", "Contractual Specification", "Basis / Scope"],
            ["Milestone Threshold", "GBP 42.00M quarter-end Recognized Contracted Net ARR", "First FY2027 quarter &gt;= GBP 42.00M"],
            ["Reporting As-Of Date", "31 December 2026 (forecast quarters 2027-Q1 to 2027-Q4)", "RelayOps Enterprise, Growth, Core"],
            ["Combine Identity", "ARR(q) = B0 * R_net(q) + N_contracted(q)", "GBP millions, cumulative quarter-end"],
            ["Proration Day-Count", "365 days/year on partial-period expansion stubs", "billed stub amount / days covered * 365"],
            ["SLA Incident Credits", "Excluded from Contracted ARR reductions", "Documented P1 outages only"],
            ["Break-Clause Window", "90 calendar days prior to ramp effective date", "Must lapse &lt;= 31 Dec 2026 to count"],
        ]),
    ]
    officepdf.build(
        os.path.join(target_dir, "series_c_covenant_and_arr_memo.pdf"),
        _to_flowables(story_cov),
        title="Series C Tranche B Covenant and ARR Recognition Memo",
        author="Anna Thomas",
        subject="Series C Tranche B ARR Covenant Definitions",
        footer="Alderbrook Systems Ltd  |  Finance & Legal Commercial Planning  |  19 November 2026",
        created=dt.datetime(2026, 11, 18, 11, 14, 22, tzinfo=LONDON_TZ),
        modified=dt.datetime(2026, 11, 19, 16, 42, 8, tzinfo=LONDON_TZ),
        body_pt=9.1,
    )

    # 2. enterprise_order_form_terms_extract.pdf
    story_terms = [
        ("h1", "Alderbrook Systems Ltd -- Enterprise Order Form Commercial Terms Extract"),
        ("p", "Prepared by: Kirsty Harrison (Enterprise Legal Counsel)  |  Reviewed by: Francesca Edwards (Head of Revenue Operations)  |  Effective Edition: FY2026-FY2027 Standard Enterprise MSA &amp; Side-Letter Riders  |  Issued: 2 December 2026"),
        ("h2", "Section 1. Standalone-Selling-Price Allocation of Implementation Services"),
        ("p", "Where an executed RelayOps Enterprise or Growth Order Form quotes a combined multi-year Total Contract Value (TCV) alongside a signed implementation side letter (recorded in the enterprise amendments archive), the stated Standalone Selling Price (SSP) of non-recurring professional services is deducted from headline TCV prior to annualizing recurring subscription fees over the multi-year contract term. Annual recurring value for a new-logo contract is therefore (headline TCV minus non-recurring professional services SSP) divided by the contract term in years."),
        ("h2", "Section 2. Multi-Year Ramp Schedules and 90-Day Convenience Break Clauses"),
        ("p", "Multi-year subscription schedules specifying Year-2 or Year-3 contracted ARR step-ups are legally binding unless modified by an executed break-clause rider. Under Alderbrook's standard convenience break-clause rider, a customer retains a unilateral right to cancel a scheduled ramp step-up by delivering written notice at least 90 calendar days prior to the ramp effective date. For Series C covenant reporting as of 31 December 2026, any scheduled ramp carrying an active 90-day break clause whose contractual notice deadline falls after 31 December 2026 is non-binding and excluded from Recognized Contracted ARR; ramps whose notice deadline fell on or before 31 December 2026 without customer termination notice are binding and recognized in their scheduled FY2027 quarter."),
        ("h2", "Section 3. Production Go-Live Provisioning Acceptance"),
        ("p", "RelayOps deployments span three technical architectures: standard UK multi-tenant cloud, federated SSO on-premises bridge, and dedicated single-tenant UK VPC cluster. Subscription billing and Recognized Contracted ARR commence upon engineering sign-off of production live availability (provisioned_live status), rather than the nominal scheduled start date recorded on the CRM order form."),
        ("h2", "Section 4. Annual Committed-Minimum API Ratchet Reset Clause"),
        ("p", "High-volume API observability customers execute either a COMMIT_RATCHET schedule or a FLEX_CAP schedule recorded in their signed enterprise amendment rider. FLEX_CAP schedules bill monthly metered overages without modifying the base contractual floor and contribute zero incremental Contracted Recurring ARR."),
        ("p", "Under a COMMIT_RATCHET schedule, the customer's committed monthly API call floor (in thousands of API calls per month) is reviewed once annually based on the trailing three-month observation window (October, November, and December 2026) and resets on the first day of the customer's FY2027 anniversary quarter:"),
        ("p", "1. Qualifying Environment Scope: Only live production traffic counts toward the ratchet review; staging and sandbox API key traffic is excluded."),
        ("p", "2. Daily Burst-Waiver Cap: To prevent short-lived traffic spikes or automated retry storms from permanently inflating contractual minimums, each calendar day's qualifying production volume is capped at the customer's contracted daily burst-waiver cap prior to summing monthly qualifying production calls."),
        ("p", "3. Sustained Three-Month Minimum and Trigger Threshold: Qualifying sustained monthly volume is the minimum of the three monthly burst-capped production totals across October, November, and December 2026 (sustained minimum = min of October, November, and December capped production totals). An automatic ratchet reset triggers if and only if that sustained three-month minimum is at least 15% above the prior monthly floor (1.15 times prior floor)."),
        ("p", "4. Reset Floor and Incremental Contracted ARR: When triggered, the new committed monthly floor resets to the greater of the prior monthly floor and 80% of the sustained three-month minimum (0.80 * sustained_min). Incremental annual contracted recurring revenue recognized in the contract's FY2027 anniversary quarter equals (new monthly floor minus prior monthly floor) times the contracted GBP rate per thousand calls times 12."),
        ("table", [
            ["API Ratchet Clause Element", "Contractual Rule"],
            ["Eligible Schedule Type", "COMMIT_RATCHET only (FLEX_CAP excluded from Contracted ARR)"],
            ["Observation Window", "Oct 2026, Nov 2026, Dec 2026 (trailing 3-month review)"],
            ["Traffic Scope", "Production traffic only (staging and sandbox keys excluded)"],
            ["Daily Burst Cap", "Daily production calls capped at the contracted daily burst-waiver cap"],
            ["Sustained Volume Statistic", "Minimum of the 3 monthly burst-capped production totals"],
            ["Trigger &amp; Reset Formula", "If sustained minimum &gt;= 1.15 * prior floor: new floor = max(prior floor, 0.80 * sustained minimum)"],
            ["Recognition Timing", "Customer's FY2027 anniversary quarter (incremental ARR = floor increase * per-1k rate * 12)"],
        ]),
    ]
    officepdf.build(
        os.path.join(target_dir, "enterprise_order_form_terms_extract.pdf"),
        _to_flowables(story_terms),
        title="Enterprise Order Form Commercial Terms Extract",
        author="Kirsty Harrison",
        subject="RelayOps Standard MSA and Side-Letter Terms",
        footer="Alderbrook Systems Ltd  |  Enterprise Legal & Revenue Operations  |  2 December 2026",
        created=dt.datetime(2026, 12, 1, 9, 32, 15, tzinfo=LONDON_TZ),
        modified=dt.datetime(2026, 12, 2, 14, 18, 44, tzinfo=LONDON_TZ),
        body_pt=9.1,
    )

    # 3. billing_v2_migration_engineering_notice.txt
    notice_txt = "\n".join([
        "ALDERBROOK SYSTEMS LTD -- BILLING ENGINEERING RELEASE NOTICE",
        "Notice ID: ENG-BILL-2026-041",
        "Author: Roger Burgess, Director of Billing Engineering",
        "Date: 16 October 2026",
        "Distribution: Billing Ops, Finance Systems, Enterprise Support",
        "",
        "Subject: Billing v1 -> v2 Cutover Completion Summary (May - September 2026)",
        "",
        "1. Automated Batch Rollout Summary",
        "Between May and September 2026, Billing Engineering migrated multi-entity Enterprise",
        "accounts from the legacy v1 seat-pack invoicing engine onto Billing v2 consolidated",
        "parent MSA seat pools. Accounts converted through the automated batch runner were",
        "logged in the automated migration export table with batch dates through 9 September 2026.",
        "",
        "2. Manual Deal Desk Consolidations",
        "A subset of Enterprise parent MSA consolidations completed manually by Deal Desk during",
        "Q2 and Q3 2026 were processed outside the automated batch runner and therefore do not",
        "appear in the automated migration log. In some cases legacy v1 subsidiary billing",
        "records were left active alongside the parent v2 account and continued issuing quarterly",
        "seat-pack invoices on standard legacy tiers. Billing Ops has been posting manual credit",
        "adjustments on legacy v1 accounts as disputes arise during routine quarterly close cycles.",
        "",
        "3. Legacy Connector Status",
        "The v1 seat-pack invoicing worker remains in read-only maintenance mode through year-end",
        "while open billing credits and legacy enterprise accounts complete review.",
        "",
        "-- Roger Burgess",
        "Director of Billing Engineering, Manchester",
        "",
    ])
    with open(os.path.join(target_dir, "billing_v2_migration_engineering_notice.txt"), "w", encoding="utf-8") as fh:
        fh.write(notice_txt)

    # 4. revops_q4_2026_closeout_notes.eml
    fq = db["fy27_queue_depth"]
    eml_txt = "\n".join([
        "From: Francesca Edwards <francesca.edwards@alderbrooksystems.co.uk>",
        "To: Joe Pearson <joe.pearson@alderbrooksystems.co.uk>",
        "Cc: Anna Thomas <anna.thomas@alderbrooksystems.co.uk>; Vincent Walters <vincent.walters@alderbrooksystems.co.uk>",
        "Date: Mon, 28 Dec 2026 16:42:18 +0000",
        "Subject: Q4 2026 Closeout Handoff & FY2027 Onboarding Queue Plan for Series C Filing",
        "Message-ID: <20261228164218.revops.4042@alderbrooksystems.co.uk>",
        "MIME-Version: 1.0",
        "Content-Type: text/plain; charset=UTF-8",
        "",
        "Hi Joe,",
        "",
        "Finance and RevOps have locked the Q4 2026 close extracts ahead of the 31 December 2026",
        "snapshot for the Series C Tranche B covenant filing. Delivery Engineering also signed off",
        "this morning on the planned concurrent enterprise implementation queue capacity entering",
        "each FY2027 quarter:",
        "",
        f"  - 2027-Q1 planned queue depth: {int(fq[0])} concurrent deployments",
        f"  - 2027-Q2 planned queue depth: {int(fq[1])} concurrent deployments",
        f"  - 2027-Q3 planned queue depth: {int(fq[2])} concurrent deployments",
        f"  - 2027-Q4 planned queue depth: {int(fq[3])} concurrent deployments",
        "",
        "Please pull the full year-end close folder and circulate the executive covenant forecast",
        "memo and workbook for Anna and Kirsty ahead of the January facility committee review.",
        "",
        "Best,",
        "Francesca Edwards",
        "Head of Revenue Operations",
        "Alderbrook Systems Ltd | London",
        "",
    ])
    with open(os.path.join(target_dir, "revops_q4_2026_closeout_notes.eml"), "w", encoding="utf-8") as fh:
        fh.write(eml_txt)


def _build_pack_tables(target_dir, db):
    """Serialize ONE unified coupled SaaS database into realistic organic operational exports."""
    rng = np.random.default_rng(core.SEED + 999)
    n_orgs = db["n_orgs"]
    org_ids = db["org_ids"]
    group_ids = db["group_ids"]
    segments = db["segments"]
    is_sub = db["is_subsidiary"]
    parent_idx = db["parent_org_idx"]
    conglom_cons = db["conglom_consolidated"]
    clusters = db["clusters"]
    sso_missing = db["sso_missing"]
    active_2026 = db["active_2026"]
    ent_shadow = db["ent_sub_shadow"]
    true_arr = db["true_arr_gbp"]
    shadow_arr = db["shadow_billed_arr_gbp"]

    # Map each org to its primary workspace_id and subscription_id (shared across ALL tables!)
    ws_ids = [f"WS-{10001 + i:05d}" for i in range(n_orgs)]
    sub_ids = [f"SUB-{20001 + i:05d}" for i in range(n_orgs)]
    # Pre-compute base workspace seats per org (consistent with workspace_usage_snapshots_2024_2026.tsv)
    org_base_seats = [
        max(8, int(round((true_arr[i] if true_arr[i] > 0 else shadow_arr[i] if shadow_arr[i] > 0 else 4800.0) / 360.0)))
        for i in range(n_orgs)
    ]
    # Pre-compute parent MSA seat pool caps for ALL multi-entity Enterprise parents (both consolidated and standalone):
    # - Consolidated groups: parent MSA seat pool covers parent + all subsidiary seats (sum <= cap)
    # - Standalone groups: parent MSA cap covers only the parent's own seats (parent + subsidiary seats > cap)
    group_members = defaultdict(list)
    for i in range(n_orgs):
        group_members[int(parent_idx[i])].append(i)
    parent_seat_caps = {}
    for g_idx, members in group_members.items():
        if segments[g_idx] == "Enterprise" and (not is_sub[g_idx]) and len(members) > 1:
            if conglom_cons[g_idx]:
                tot_seats = sum(org_base_seats[m] for m in members)
                parent_seat_caps[g_idx] = int(math.ceil((tot_seats * 1.15) / 10.0) * 10)
            else:
                # Standalone parent cap covers parent's own seats only (subsidiary has separate standalone contract)
                parent_seat_caps[g_idx] = int(math.ceil((org_base_seats[g_idx] * 1.05) / 10.0) * 10)

    # Recover signup_quarter, term_yrs, prior_completed_gates, next_renewal_quarter per org from core arrays
    act_lookup = {}
    for pos, idx in enumerate(db["active_indices"]):
        rq = int(db["act_ren_qtr"][pos])
        t_yr = int(db["act_term_yrs"][pos])
        t_prev = float(db["act_t_prev"][pos])
        t_cur = float(db["act_t_cur"][pos])
        prior_gates = int(round(t_prev / t_yr)) if t_prev > 0 else 0
        next_q_str = f"2027-Q{rq}" if 1 <= rq <= 4 else "2028-Q1+"
        act_lookup[int(idx)] = (t_yr, prior_gates, t_prev, t_cur, next_q_str)

    # Pre-compute signup_q_idx for every org first so subsidiaries never pre-date their parents
    org_signup_q = {}
    for i in range(n_orgs):
        if i in act_lookup:
            _, _, _, t_cur, next_q = act_lookup[i]
            sq_i = (core.Q_2027_Q1 + (int(next_q[-1]) - 1 if next_q.startswith("2027-Q") else 4)) - int(round(t_cur * 4))
            org_signup_q[i] = max(0, min(19, sq_i))
        else:
            org_signup_q[i] = int(rng.integers(4, 15))
    for i in range(n_orgs):
        if is_sub[i]:
            p = int(parent_idx[i])
            p_sq = org_signup_q.get(p, 8)
            if ent_shadow[i]:
                org_signup_q[i] = min(17, max(p_sq, int(rng.integers(max(8, p_sq), 18))))
            else:
                org_signup_q[i] = max(org_signup_q[i], p_sq)

    # Also capture historical gate info for inactive/churned orgs
    hist_by_org = defaultdict(list)
    for row in db["hist_renewals"]:
        hist_by_org[int(row[0])].append(row)

    # 1. crm_account_hierarchy_2026.csv (3,847 rows, organic non-round, shuffled, no single-table shadow shortcut)
    pods = ["London-City", "London-West", "Manchester-North", "Edinburgh-East", "Midlands", "Bristol-South"]
    hier_rows = []
    for i in range(n_orgs):
        p = int(parent_idx[i])
        msa_cap = ""
        if p in parent_seat_caps:
            msa_cap = str(parent_seat_caps[p])
        if i in act_lookup:
            t_yr, prior_gates, t_prev, t_cur, next_q = act_lookup[i]
            status_q4 = "active"
            signup_q_str = _q_label(org_signup_q[i])
        elif ent_shadow[i]:
            # Uncancelled legacy v1 shell in CRM still carries its stale legacy renewal schedule (indistinguishable from standalone in CRM alone!)
            if p in act_lookup:
                t_yr, prior_gates, t_prev, t_cur, next_q = act_lookup[p]
            else:
                t_yr, prior_gates, t_prev, t_cur, next_q = 2, 1, 2.0, 4.0, "2027-Q2"
            status_q4 = "active"
            signup_q_str = _q_label(org_signup_q[i])
        else:
            status_q4 = "churned"
            hr = hist_by_org.get(i)
            t_yr = int(hr[-1][1]) if hr else 1
            prior_gates = len(hr) if hr else 0
            t_prev, t_cur = "", ""
            next_q = ""
            signup_q_str = _q_label(org_signup_q[i])

        pod_val = "" if rng.random() < 0.042 else str(rng.choice(pods))
        hier_rows.append({
            "org_id": str(org_ids[i]),
            "corporate_group_id": str(group_ids[i]),
            "parent_org_id": str(org_ids[p]),
            "primary_workspace_id": ws_ids[i],
            "subscription_id": sub_ids[i],
            "is_subsidiary": int(is_sub[i]),
            "segment": str(segments[i]),
            "cluster_region": str(clusters[i]),
            "signup_quarter": signup_q_str,
            "contract_term_years": t_yr,
            "billing_cadence": str(db["cadence"][i]),
            "account_status_2026q4": status_q4,
            "parent_msa_seat_pool_cap": msa_cap,
            "prior_completed_gates": prior_gates,
            "prev_gate_tenure_yrs": "" if t_prev == "" else f"{t_prev:.1f}",
            "next_gate_tenure_yrs": "" if t_cur == "" else f"{t_cur:.1f}",
            "next_renewal_quarter": next_q,
            "account_region_pod": pod_val,
        })
    perm_hier = rng.permutation(len(hier_rows))
    hier_rows = [hier_rows[k] for k in perm_hier]
    _write_csv(
        os.path.join(target_dir, "crm_account_hierarchy_2026.csv"),
        list(hier_rows[0].keys()),
        hier_rows,
    )

    # 2. billing_migration_map.csv (24 rows = 32% automated batch coverage of 74 shadow shells)
    mig_rows = []
    batch_dates = ["2026-05-19", "2026-06-14", "2026-07-22", "2026-08-18", "2026-09-09"]
    for idx in np.where(db["in_migration_map"])[0]:
        p = int(parent_idx[idx])
        mig_rows.append({
            "legacy_v1_org_id": str(org_ids[idx]),
            "legacy_v1_subscription_id": sub_ids[idx],
            "target_v2_parent_org_id": str(org_ids[p]),
            "corporate_group_id": str(group_ids[idx]),
            "migration_batch_date": str(rng.choice(batch_dates)),
            "migration_mode": "automated_batch",
        })
    _write_csv(
        os.path.join(target_dir, "billing_migration_map.csv"),
        list(mig_rows[0].keys()),
        mig_rows,
    )

    # 3. billing_ledger_2024_2026.csv (~46k-63k rows, large messy CSV #1, exact 2026-Q4 conservation)
    depts = ["IT Ops", "Platform Eng", "Procurement", "Finance AP", "DevSecOps", ""]
    ledger_rows = []
    inv_seq = 500001
    # Historical 2024-Q1..2026-Q3 recurring rows + 2026-Q4 exact rows
    for i in range(n_orgs):
        if active_2026[i]:
            if ent_shadow[i]:
                # Shadow shell billed on v1_legacy quarterly seat-pack grid since 2024-Q2
                q_amt = round(float(shadow_arr[i]) / 4.0, 2)
                for q_idx in range(9, 20):  # 2024-Q2..2026-Q4
                    ql = _q_label(q_idx)
                    po = "" if rng.random() < 0.048 else f"PO-{rng.integers(10000, 99999)}"
                    ledger_rows.append({
                        "invoice_id": f"INV-{inv_seq}",
                        "org_id": str(org_ids[i]),
                        "subscription_id": sub_ids[i],
                        "billing_quarter": ql,
                        "invoice_date": Q_START_DATES[ql],
                        "line_type": "RECURRING_SUBSCRIPTION",
                        "period_start_date": Q_START_DATES[ql],
                        "period_end_date": Q_END_DATES[ql],
                        "days_covered": (dt.date.fromisoformat(Q_END_DATES[ql]) - dt.date.fromisoformat(Q_START_DATES[ql])).days + 1,
                        "billed_amount_gbp": f"{q_amt:.2f}",
                        "billing_system": "v1_legacy",
                        "po_reference": po,
                        "billing_contact_dept": str(rng.choice(depts, p=[0.22, 0.24, 0.20, 0.19, 0.11, 0.04])),
                    })
                    inv_seq += 1
                # Generic CREDIT_ADJUSTMENT on 80% of shadow shells in 2026-Q4 (NO reason code!)
                if db["overlap_credit_has"][i]:
                    cred_amt = -round(float(db["overlap_credit_arr_gbp"][i]) / 4.0, 2)
                    ledger_rows.append({
                        "invoice_id": f"INV-{inv_seq}",
                        "org_id": str(org_ids[i]),
                        "subscription_id": sub_ids[i],
                        "billing_quarter": "2026-Q4",
                        "invoice_date": f"2026-12-{int(rng.integers(10, 27)):02d}",
                        "line_type": "CREDIT_ADJUSTMENT",
                        "period_start_date": "2026-10-01",
                        "period_end_date": "2026-12-31",
                        "days_covered": 92,
                        "billed_amount_gbp": f"{cred_amt:.2f}",
                        "billing_system": "v1_legacy",
                        "po_reference": "",
                        "billing_contact_dept": "Finance AP",
                    })
                    inv_seq += 1
            else:
                # Active non-shadow org
                q4_base_qtr = round(float(db["q4_billed_gross_gbp"][i] - db["proration_stub_billed_gbp"][i]), 2)
                # Generate realistic historical quarters back to ~2024-Q1..2026-Q3
                start_q = int(rng.integers(8, 17))
                for q_idx in range(start_q, 19):
                    ql = _q_label(q_idx)
                    hist_amt = round(q4_base_qtr * float(rng.uniform(0.92, 1.03)), 2)
                    bsys = "v1_legacy" if q_idx < 17 else "v2_core"
                    po = "" if rng.random() < 0.045 else f"PO-{rng.integers(10000, 99999)}"
                    ledger_rows.append({
                        "invoice_id": f"INV-{inv_seq}",
                        "org_id": str(org_ids[i]),
                        "subscription_id": sub_ids[i],
                        "billing_quarter": ql,
                        "invoice_date": Q_START_DATES[ql],
                        "line_type": "RECURRING_SUBSCRIPTION",
                        "period_start_date": Q_START_DATES[ql],
                        "period_end_date": Q_END_DATES[ql],
                        "days_covered": (dt.date.fromisoformat(Q_END_DATES[ql]) - dt.date.fromisoformat(Q_START_DATES[ql])).days + 1,
                        "billed_amount_gbp": f"{hist_amt:.2f}",
                        "billing_system": bsys,
                        "po_reference": po,
                        "billing_contact_dept": str(rng.choice(depts, p=[0.22, 0.24, 0.20, 0.19, 0.11, 0.04])),
                    })
                    inv_seq += 1
                # Exact 2026-Q4 recurring line
                po = "" if rng.random() < 0.045 else f"PO-{rng.integers(10000, 99999)}"
                ledger_rows.append({
                    "invoice_id": f"INV-{inv_seq}",
                    "org_id": str(org_ids[i]),
                    "subscription_id": sub_ids[i],
                    "billing_quarter": "2026-Q4",
                    "invoice_date": "2026-10-01",
                    "line_type": "RECURRING_SUBSCRIPTION",
                    "period_start_date": "2026-10-01",
                    "period_end_date": "2026-12-31",
                    "days_covered": 92,
                    "billed_amount_gbp": f"{q4_base_qtr:.2f}",
                    "billing_system": "v2_core",
                    "po_reference": po,
                    "billing_contact_dept": str(rng.choice(depts, p=[0.22, 0.24, 0.20, 0.19, 0.11, 0.04])),
                })
                inv_seq += 1
                # Exact mid-December proration stub if applicable
                if db["proration_stub_days"][i] > 0:
                    d_cov = int(db["proration_stub_days"][i])
                    s_day = 32 - d_cov
                    ledger_rows.append({
                        "invoice_id": f"INV-{inv_seq}",
                        "org_id": str(org_ids[i]),
                        "subscription_id": sub_ids[i],
                        "billing_quarter": "2026-Q4",
                        "invoice_date": f"2026-12-{s_day:02d}",
                        "line_type": "PRORATION_STUB",
                        "period_start_date": f"2026-12-{s_day:02d}",
                        "period_end_date": "2026-12-31",
                        "days_covered": d_cov,
                        "billed_amount_gbp": f"{float(db['proration_stub_billed_gbp'][i]):.2f}",
                        "billing_system": "v2_core",
                        "po_reference": po,
                        "billing_contact_dept": "Procurement",
                    })
                    inv_seq += 1
                # Exact generic CREDIT_ADJUSTMENT for Nov 2026 uk-man-02 P1 SLA outage (NO reason code!)
                if db["sla_credit_has"][i]:
                    sla_amt = -round(float(db["sla_credit_qtr_gbp"][i]), 2)
                    ledger_rows.append({
                        "invoice_id": f"INV-{inv_seq}",
                        "org_id": str(org_ids[i]),
                        "subscription_id": sub_ids[i],
                        "billing_quarter": "2026-Q4",
                        "invoice_date": f"2026-11-{int(rng.integers(18, 27)):02d}",
                        "line_type": "CREDIT_ADJUSTMENT",
                        "period_start_date": "2026-11-14",
                        "period_end_date": "2026-11-15",
                        "days_covered": 2,
                        "billed_amount_gbp": f"{sla_amt:.2f}",
                        "billing_system": "v2_core",
                        "po_reference": "",
                        "billing_contact_dept": "Finance AP",
                    })
                    inv_seq += 1
        else:
            # Churned historical org: 2-5 historical billing lines ending prior to 2026-Q4
            end_q = int(rng.integers(10, 19))
            start_q = max(8, end_q - int(rng.integers(2, 6)))
            q_amt = round(float(rng.lognormal(np.log(2400.0), 0.45)), 2)
            for q_idx in range(start_q, end_q):
                ql = _q_label(q_idx)
                ledger_rows.append({
                    "invoice_id": f"INV-{inv_seq}",
                    "org_id": str(org_ids[i]),
                    "subscription_id": sub_ids[i],
                    "billing_quarter": ql,
                    "invoice_date": Q_START_DATES[ql],
                    "line_type": "RECURRING_SUBSCRIPTION",
                    "period_start_date": Q_START_DATES[ql],
                    "period_end_date": Q_END_DATES[ql],
                    "days_covered": (dt.date.fromisoformat(Q_END_DATES[ql]) - dt.date.fromisoformat(Q_START_DATES[ql])).days + 1,
                    "billed_amount_gbp": f"{q_amt:.2f}",
                    "billing_system": "v1_legacy",
                    "po_reference": "" if rng.random() < 0.06 else f"PO-{rng.integers(10000, 99999)}",
                    "billing_contact_dept": str(rng.choice(depts, p=[0.22, 0.24, 0.20, 0.19, 0.11, 0.04])),
                })
                inv_seq += 1

    # Shuffle billing ledger rows slightly by quarter/date realism (not sorted strictly by org_id!)
    perm_led = rng.permutation(len(ledger_rows))
    ledger_rows = [ledger_rows[k] for k in perm_led]
    _write_csv(
        os.path.join(target_dir, "billing_ledger_2024_2026.csv"),
        list(ledger_rows[0].keys()),
        ledger_rows,
    )

    # 4. bank_ar_settlements_2026.csv (2026-Q1..Q4 wires; exact Q4 GBP 8.9452M closure, ZERO cash on shadow shells!)
    bank_rows = []
    set_seq = 800001
    for i in range(n_orgs):
        if not (active_2026[i] and (not ent_shadow[i])):
            continue
        q4_cash = round(float(db["q4_bank_settled_gbp"][i]), 2)
        # Historical 2026-Q1..Q3 settlements
        for ql, m_end in (("2026-Q1", "2026-03"), ("2026-Q2", "2026-06"), ("2026-Q3", "2026-09")):
            if rng.random() < 0.88:
                amt = round(q4_cash * float(rng.uniform(0.94, 1.04)), 2)
                bank_rows.append({
                    "settlement_id": f"WIRE-{set_seq}",
                    "org_id": str(org_ids[i]),
                    "corporate_group_id": str(group_ids[i]),
                    "billing_quarter": ql,
                    "settlement_date": f"{m_end}-{int(rng.integers(10, 28)):02d}",
                    "remittance_batch_id": f"BACS-{ql.replace('-', '')}-{int(rng.integers(10, 39))}",
                    "settled_amount_gbp": f"{amt:.2f}",
                    "ar_timing_status": "settled_in_quarter",
                    "remittance_memo": "" if rng.random() < 0.055 else f"RelayOps {ql} Recurring",
                })
                set_seq += 1
        # Exact 2026-Q4 settlement (2.6% ar_timing_flag noted as pending_ar_clearing_jan27 but booked for Q4)
        ar_stat = "ar_timing_jan27_clear" if db["ar_timing_flag"][i] else "settled_in_quarter"
        s_date = "2026-12-30" if db["ar_timing_flag"][i] else f"2026-12-{int(rng.integers(2, 29)):02d}"
        bank_rows.append({
            "settlement_id": f"WIRE-{set_seq}",
            "org_id": str(org_ids[i]),
            "corporate_group_id": str(group_ids[i]),
            "billing_quarter": "2026-Q4",
            "settlement_date": s_date,
            "remittance_batch_id": f"BACS-2026Q4-{int(rng.integers(10, 42))}",
            "settled_amount_gbp": f"{q4_cash:.2f}",
            "ar_timing_status": ar_stat,
            "remittance_memo": "" if rng.random() < 0.055 else f"RelayOps 2026-Q4 Recurring",
        })
        set_seq += 1
    perm_bk = rng.permutation(len(bank_rows))
    bank_rows = [bank_rows[k] for k in perm_bk]
    _write_csv(
        os.path.join(target_dir, "bank_ar_settlements_2026.csv"),
        list(bank_rows[0].keys()),
        bank_rows,
    )

    # 5. cluster_outage_incident_log_2026.json
    inc_log = {
        "log_source": "Alderbrook SRE Incident Management Archive",
        "as_of_date": "2026-12-31",
        "incidents": [
            {
                "incident_id": "INC-2026-0318",
                "cluster_region": "uk-lon-01",
                "severity": "P3",
                "start_utc": "2026-03-18T02:14:00Z",
                "end_utc": "2026-03-18T02:39:00Z",
                "duration_minutes": 25,
                "sla_breach": False,
                "sla_credit_triggered": False,
                "summary": "Brief webhook delivery queueing during TLS cert rotation; within 99.95% monthly SLA.",
            },
            {
                "incident_id": "INC-2026-0729",
                "cluster_region": "uk-edi-03",
                "severity": "P3",
                "start_utc": "2026-07-29T04:05:00Z",
                "end_utc": "2026-07-29T04:22:00Z",
                "duration_minutes": 17,
                "sla_breach": False,
                "sla_credit_triggered": False,
                "summary": "Read-replica failover during scheduled index compaction; no customer SLA breach.",
            },
            {
                "incident_id": "INC-2026-1114",
                "cluster_region": "uk-man-02",
                "severity": "P1",
                "start_utc": "2026-11-14T19:12:00Z",
                "end_utc": "2026-11-15T00:01:00Z",
                "duration_minutes": 289,
                "sla_breach": True,
                "sla_credit_triggered": True,
                "credit_issuance_window": "2026-11-18 to 2026-11-26",
                "credit_range_pct_quarterly_fee": "15% to 26%",
                "summary": "Core BGP routing flap on uk-man-02 Manchester availability zone causing 4.8h workflow execution disruption; one-time P1 SLA billing credits issued to impacted active uk-man-02 accounts.",
            },
        ],
    }
    with open(os.path.join(target_dir, "cluster_outage_incident_log_2026.json"), "w", encoding="utf-8") as fh:
        json.dump(inc_log, fh, indent=2)

    # 6. workspace_usage_snapshots_2024_2026.tsv (~27k rows, large messy TSV #2, 3.8% missing sso_domain_hash)
    apm_tiers = ["standard_traces", "full_ebpf", "basic_logs", ""]
    ws_rows = []
    for i in range(n_orgs):
        sso_h = "" if sso_missing[i] else _sso_hash(group_ids[i])
        base_seats = max(8, int(round((true_arr[i] if true_arr[i] > 0 else shadow_arr[i] if shadow_arr[i] > 0 else 4800.0) / 360.0)))
        # Emit historical snapshots + exact 2026-Q4 snapshot for active orgs
        q_list = list(range(12, 20)) if active_2026[i] else list(range(10, int(rng.integers(13, 18))))
        for q_idx in q_list:
            ql = _q_label(q_idx)
            is_q4 = (q_idx == 19)
            wh_v = int(db["webhook_integrations_cnt"][i]) if is_q4 else max(0, int(db["webhook_integrations_cnt"][i]) + int(rng.integers(-1, 2)))
            ud_v = float(db["seat_util_6m_delta"][i]) if is_q4 else round(float(np.clip(db["seat_util_6m_delta"][i] + rng.normal(0, 0.03), -0.45, 0.30)), 4)
            et_v = int(db["escalated_tickets_qtr"][i]) if is_q4 else max(0, int(db["escalated_tickets_qtr"][i]) + int(rng.integers(-1, 2)))
            seats_v = base_seats if is_q4 else max(5, int(round(base_seats * float(rng.uniform(0.88, 1.08)))))
            ws_rows.append({
                "org_id": str(org_ids[i]),
                "workspace_id": ws_ids[i],
                "snapshot_quarter": ql,
                "active_seats": seats_v,
                "sso_domain_hash": sso_h,
                "webhook_integrations_cnt": wh_v,
                "sso_enforced": int(db["sso_enforced_flag"][i]),
                "multi_region": int(db["multi_region_flag"][i]),
                "seat_util_6m_delta": f"{ud_v:.4f}",
                "sponsor_turnover": int(db["sponsor_turnover_flag"][i]),
                "escalated_tickets_qtr": et_v,
                "optional_apm_tier": str(rng.choice(apm_tiers, p=[0.42, 0.31, 0.22, 0.05])),
            })
    perm_ws = rng.permutation(len(ws_rows))
    ws_rows = [ws_rows[k] for k in perm_ws]
    _write_csv(
        os.path.join(target_dir, "workspace_usage_snapshots_2024_2026.tsv"),
        list(ws_rows[0].keys()),
        ws_rows,
        delimiter="\t",
    )

    # 7. subscription_renewals_2024_2026.csv (exact 3,298 completed renewal gates, 0 shadow rows)
    # Compute monotonic gate_quarter per org so gate_number 1 < 2 < 3 chronologically inside 2024-Q1..2026-Q4
    org_max_tcur = defaultdict(float)
    for row in db["hist_renewals"]:
        oi = int(row[0])
        org_max_tcur[oi] = max(org_max_tcur[oi], float(row[4]))
    org_last_gq = {}
    for oi, max_tc in org_max_tcur.items():
        # Anchor each org's latest completed gate in 2025-Q1..2026-Q4 (earlier gates step back by exact term*4 quarters)
        min_last = min(19, 8 + int(round((max_tc - 1.0) * 4)))
        org_last_gq[oi] = min(19, max(min_last, 16 + (oi * 7) % 4))

    ren_rows = []
    for k, row in enumerate(db["hist_renewals"]):
        oi = int(row[0])
        term = int(row[1])
        gnum = int(row[2])
        t_prev = float(row[3])
        t_cur = float(row[4])
        renewed = int(row[5])
        log_r = float(row[6])
        ratio_str = f"{math.exp(log_r):.6f}" if renewed == 1 else ""
        # Strictly monotonic: earlier gates precede latest gate by exact (max_tcur - t_cur) * 4 quarters
        q_back = int(round((org_max_tcur[oi] - t_cur) * 4))
        gq_idx = max(4, min(19, org_last_gq[oi] - q_back))
        ren_rows.append({
            "renewal_event_id": f"REN-{30001 + k:05d}",
            "org_id": str(org_ids[oi]),
            "subscription_id": sub_ids[oi],
            "segment": str(segments[oi]),
            "contract_term_years": term,
            "gate_number": gnum,
            "prev_gate_tenure_yrs": f"{t_prev:.1f}",
            "gate_tenure_yrs": f"{t_cur:.1f}",
            "gate_quarter": _q_label(gq_idx),
            "renewed": renewed,
            "post_renewal_arr_ratio": ratio_str,
            "webhook_integrations_cnt": int(db["webhook_integrations_cnt"][oi]),
            "sso_enforced": int(db["sso_enforced_flag"][oi]),
            "multi_region": int(db["multi_region_flag"][oi]),
            "seat_util_6m_delta": f"{float(db['seat_util_6m_delta'][oi]):.4f}",
            "sponsor_turnover": int(db["sponsor_turnover_flag"][oi]),
            "escalated_tickets_qtr": int(db["escalated_tickets_qtr"][oi]),
        })
    perm_ren = rng.permutation(len(ren_rows))
    ren_rows = [ren_rows[k] for k in perm_ren]
    _write_csv(
        os.path.join(target_dir, "subscription_renewals_2024_2026.csv"),
        list(ren_rows[0].keys()),
        ren_rows,
    )

    # 8. crm_order_forms_2024_2027.csv & 9. signed_enterprise_amendments.jsonl
    #    Includes all 518 FY2027 new-logo deals (prospective ORG-3848..4365), 248 multi-year ramps, and 248 API contracts
    channels = ["Direct-UK", "AWS-Marketplace", "Partner-SI", "Executive-Inbound", ""]
    of_rows = []
    amend_lines = []
    d0_2027 = dt.date(2027, 1, 1)

    # 8a. 518 FY2027 new-logo order forms
    for k in range(len(db["deal_rec_arr_gbp"])):
        of_id = f"OF-NL-{60001 + k:05d}"
        oid = str(db["deal_prospective_org_ids"][k])
        sq = int(db["deal_sched_qtr"][k])
        abs_d = int(db["deal_sched_abs_day"][k])
        s_date = (d0_2027 + dt.timedelta(days=abs_d)).isoformat()
        sig_date = (dt.date(2026, 12, 28) - dt.timedelta(days=int(rng.integers(2, 65)))).isoformat()
        of_rows.append({
            "order_form_id": of_id,
            "order_form_type": "new_logo_fy2027",
            "org_id": oid,
            "signed_date": sig_date,
            "scheduled_start_date": s_date,
            "scheduled_start_quarter": f"2027-Q{sq}",
            "projected_qtr_queue_depth": int(db["fy27_queue_depth"][sq - 1]),
            "contract_term_years": int(db["deal_term_yrs"][k]),
            "deployment_arch": str(db["deal_arch"][k]),
            "headline_tcv_gbp": f"{float(db['deal_tcv_gbp'][k]):.2f}",
            "scheduled_ramp_arr_gbp": "",
            "partner_channel_code": str(rng.choice(channels, p=[0.46, 0.24, 0.16, 0.09, 0.05])),
        })
        if db["deal_has_ps"][k]:
            amend_lines.append({
                "amendment_id": f"AMD-PS-{60001 + k:05d}",
                "order_form_id": of_id,
                "org_id": oid,
                "amendment_type": "ps_ssp_carveout",
                "signed_date": sig_date,
                "ps_fee_ssp_gbp": round(float(db["deal_ps_fee_gbp"][k]), 2),
                "notes": "Non-recurring implementation SSP carved out from recurring TCV per MSA Section 1.",
            })

    # 8b. 248 multi-year ramp step-ups
    q_eff_dates = {1: dt.date(2027, 2, 15), 2: dt.date(2027, 5, 15), 3: dt.date(2027, 8, 15), 4: dt.date(2027, 11, 15)}
    for k in range(len(db["ramp_arr_gbp"])):
        of_id = f"OF-RP-{70001 + k:05d}"
        oi = int(db["ramp_org_idx"][k])
        oid = str(org_ids[oi])
        rq = int(db["ramp_qtr"][k])
        eff_dt = q_eff_dates[rq] + dt.timedelta(days=int(rng.integers(-10, 12)))
        sig_date = (dt.date(2025, 6, 1) + dt.timedelta(days=int(rng.integers(0, 320)))).isoformat()
        of_rows.append({
            "order_form_id": of_id,
            "order_form_type": "scheduled_ramp_fy2027",
            "org_id": oid,
            "signed_date": sig_date,
            "scheduled_start_date": eff_dt.isoformat(),
            "scheduled_start_quarter": f"2027-Q{rq}",
            "projected_qtr_queue_depth": "",
            "contract_term_years": 3,
            "deployment_arch": "",
            "headline_tcv_gbp": "",
            "scheduled_ramp_arr_gbp": f"{float(db['ramp_arr_gbp'][k]):.2f}",
            "partner_channel_code": str(rng.choice(channels, p=[0.46, 0.24, 0.16, 0.09, 0.05])),
        })
        if db["ramp_has_break_clause"][k]:
            # Notice deadline <= 2026-12-31 iff ramp_notice_lapsed, else > 2026-12-31
            if db["ramp_notice_lapsed"][k]:
                nd = dt.date(2026, 11, 10) + dt.timedelta(days=int(rng.integers(0, 38)))
            else:
                # For Q1 unwaived ramps, effective date late March -> 90d deadline early Jan 2027; for Q2..Q4, 90d before eff_dt
                nd = max(dt.date(2027, 1, 5), eff_dt - dt.timedelta(days=90))
            amend_lines.append({
                "amendment_id": f"AMD-BC-{70001 + k:05d}",
                "order_form_id": of_id,
                "org_id": oid,
                "amendment_type": "convenience_break_clause",
                "signed_date": sig_date,
                "has_90d_break_clause": True,
                "notice_deadline_date": nd.isoformat(),
                "termination_notice_received": False,
            })

    # 8c. 248 API-tiered contract schedules (158 COMMIT_RATCHET, 90 FLEX_CAP)
    # Compute safe daily burst waiver cap strictly above normal monthly average so daily capping reproduces m_prod_capped_k EXACTLY!
    month_days = (31, 30, 31)
    safe_caps = np.zeros(len(db["api_orgs"]))
    for k in range(len(db["api_orgs"])):
        max_norm_day = max(float(db["m_prod_capped_k"][k, m]) / month_days[m] for m in range(3))
        safe_caps[k] = round(max(float(db["api_burst_cap_k_day"][k]), max_norm_day * 1.12), 2)

    for k in range(len(db["api_orgs"])):
        of_id = f"OF-AP-{80001 + k:05d}"
        oi = int(db["api_orgs"][k])
        oid = str(org_ids[oi])
        aq = int(db["api_anniv_qtr"][k])
        sig_date = (dt.date(2025, 1, 15) + dt.timedelta(days=int(rng.integers(0, 420)))).isoformat()
        of_rows.append({
            "order_form_id": of_id,
            "order_form_type": "api_tier_schedule",
            "org_id": oid,
            "signed_date": sig_date,
            "scheduled_start_date": q_eff_dates[aq].isoformat(),
            "scheduled_start_quarter": f"2027-Q{aq}",
            "projected_qtr_queue_depth": "",
            "contract_term_years": 2,
            "deployment_arch": "",
            "headline_tcv_gbp": "",
            "scheduled_ramp_arr_gbp": "",
            "partner_channel_code": str(rng.choice(channels, p=[0.46, 0.24, 0.16, 0.09, 0.05])),
        })
        amend_lines.append({
            "amendment_id": f"AMD-AP-{80001 + k:05d}",
            "order_form_id": of_id,
            "org_id": oid,
            "amendment_type": "api_ratchet_schedule",
            "signed_date": sig_date,
            "api_schedule_type": "COMMIT_RATCHET" if db["api_is_ratchet"][k] else "FLEX_CAP",
            "anniversary_quarter": f"2027-Q{aq}",
            "prior_monthly_floor_k": round(float(db["api_prior_floor_k"][k]), 1),
            "unit_rate_gbp_per_k": round(float(db["api_unit_rate_gbp_per_k"][k]), 2),
            "daily_burst_waiver_cap_k": float(safe_caps[k]),
        })

    perm_of = rng.permutation(len(of_rows))
    of_rows = [of_rows[k] for k in perm_of]
    _write_csv(
        os.path.join(target_dir, "crm_order_forms_2024_2027.csv"),
        list(of_rows[0].keys()),
        of_rows,
    )
    perm_am = rng.permutation(len(amend_lines))
    with open(os.path.join(target_dir, "signed_enterprise_amendments.jsonl"), "w", encoding="utf-8") as fh:
        for k in perm_am:
            fh.write(json.dumps(amend_lines[k]) + "\n")

    # 10. implementation_provisioning_log_2024_2026.csv (exact 1,142 completed deployments)
    arch_notes = {
        "standard_cloud": ["Standard handoff", "Workspace webhook validation passed", "Tenant onboarding complete", ""],
        "sso_onprem_bridge": ["Customer IdP delay resolved", "SAML metadata exchange complete", "On-prem bridge agent synced", ""],
        "dedicated_uk_vpc": ["UK VPC peering verified", "Firewall sign-off complete", "Dedicated KMS key rotation verified", ""],
    }
    prov_rows = []
    for k in range(len(db["hist_prov_lag_days"])):
        oi = int(db["hist_prov_org_idx"][k])
        q_idx = int(db["hist_prov_qtr_idx"][k]) + core.Q_2024_Q1
        ql = _q_label(q_idx)
        arch = str(db["hist_prov_arch"][k])
        lag = float(db["hist_prov_lag_days"][k])
        s_dt = dt.date.fromisoformat(Q_START_DATES[ql]) + dt.timedelta(days=int(rng.integers(5, 72)))
        # Ensure provisioned_live_date <= 2026-12-30
        max_s = dt.date(2026, 12, 30) - dt.timedelta(days=int(math.ceil(lag)))
        if s_dt > max_s:
            s_dt = max_s - dt.timedelta(days=int(rng.integers(1, 15)))
        live_dt = s_dt + dt.timedelta(days=int(round(lag)))
        prov_rows.append({
            "deployment_id": f"DEP-{40001 + k:05d}",
            "org_id": str(org_ids[oi]),
            "deployment_arch": arch,
            "scheduled_quarter": ql,
            "qtr_queue_depth": int(db["hist_queue_depth"][k]),
            "scheduled_start_date": s_dt.isoformat(),
            "provisioned_live_date": live_dt.isoformat(),
            "provisioning_lag_days": f"{lag:.1f}",
            "engineer_notes": str(rng.choice(arch_notes[arch], p=[0.40, 0.32, 0.22, 0.06])),
        })
    perm_pr = rng.permutation(len(prov_rows))
    prov_rows = [prov_rows[k] for k in perm_pr]
    _write_csv(
        os.path.join(target_dir, "implementation_provisioning_log_2024_2026.csv"),
        list(prov_rows[0].keys()),
        prov_rows,
    )

    # 11. api_daily_burst_log_2026.csv (~36k rows, Oct-Dec 2026 daily production + staging volume)
    #     Daily capping at safe_caps[k] reproduces m_prod_capped_k EXACTLY to 4 decimals!
    api_rows = []
    log_seq = 900001
    months_info = [(0, "2026-10", 31), (1, "2026-11", 30), (2, "2026-12", 31)]
    ing_regs = ["eu-west-2a", "eu-west-2b", "uk-man-edge", ""]
    for k in range(len(db["api_orgs"])):
        oi = int(db["api_orgs"][k])
        oid = str(org_ids[oi])
        cap_k = float(safe_caps[k])
        for m_idx, ym, ndays in months_info:
            target_capped = float(db["m_prod_capped_k"][k, m_idx])
            target_raw_prod = float(db["m_raw_total_k"][k, m_idx] - db["staging_k"][k, m_idx])
            burst_ex = max(0.0, target_raw_prod - target_capped)
            target_stg = float(db["staging_k"][k, m_idx])

            # Construct ndays daily production values whose capped sum == target_capped and raw sum == target_raw_prod
            if burst_ex > 1e-6:
                # 2 incident spike days split burst_ex asymmetrically (never identical 4-decimal values!)
                n_spikes = 2
                rem_prod = target_capped - n_spikes * cap_k
                if rem_prod <= 0:
                    n_spikes = 1
                    rem_prod = max(0.5, target_capped - cap_k)
                w_norm = rng.uniform(0.92, 1.08, size=ndays - n_spikes)
                norm_days = rem_prod * (w_norm / np.sum(w_norm))
                if np.max(norm_days) >= cap_k:
                    norm_days = np.full(ndays - n_spikes, rem_prod / (ndays - n_spikes))
                spike_idx = sorted(rng.choice(ndays, size=n_spikes, replace=False).tolist())
                if n_spikes == 2:
                    s_frac = float(rng.uniform(0.32, 0.46))
                    spike_add = [burst_ex * s_frac, burst_ex * (1.0 - s_frac)]
                else:
                    spike_add = [burst_ex]
                prod_days = np.zeros(ndays)
                ni = 0
                si = 0
                for d_i in range(ndays):
                    if d_i in spike_idx:
                        prod_days[d_i] = cap_k + spike_add[si]
                        si += 1
                    else:
                        prod_days[d_i] = norm_days[ni]
                        ni += 1
            else:
                w_norm = rng.uniform(0.92, 1.08, size=ndays)
                prod_days = target_capped * (w_norm / np.sum(w_norm))
                if np.max(prod_days) >= cap_k:
                    prod_days = np.full(ndays, target_capped / ndays)

            # Emit production daily rows
            for d_i in range(ndays):
                api_rows.append({
                    "log_id": f"API-{log_seq}",
                    "org_id": oid,
                    "usage_date": f"{ym}-{d_i + 1:02d}",
                    "usage_month": ym,
                    "environment": "production",
                    "api_calls_k": f"{prod_days[d_i]:.4f}",
                    "ingest_region": str(rng.choice(ing_regs, p=[0.44, 0.34, 0.19, 0.03])),
                })
                log_seq += 1

            # Emit staging rows on ~18 active dev days per month summing exactly to target_stg
            n_stg_days = int(rng.integers(15, 22))
            stg_days = sorted(rng.choice(ndays, size=n_stg_days, replace=False).tolist())
            w_stg = rng.uniform(0.65, 1.35, size=n_stg_days)
            stg_vals = target_stg * (w_stg / np.sum(w_stg))
            for d_i, sv in zip(stg_days, stg_vals):
                api_rows.append({
                    "log_id": f"API-{log_seq}",
                    "org_id": oid,
                    "usage_date": f"{ym}-{d_i + 1:02d}",
                    "usage_month": ym,
                    "environment": "staging",
                    "api_calls_k": f"{sv:.4f}",
                    "ingest_region": str(rng.choice(ing_regs, p=[0.44, 0.34, 0.19, 0.03])),
                })
                log_seq += 1

    perm_api = rng.permutation(len(api_rows))
    api_rows = [api_rows[k] for k in perm_api]
    _write_csv(
        os.path.join(target_dir, "api_daily_burst_log_2026.csv"),
        list(api_rows[0].keys()),
        api_rows,
    )

    # 12 & 13. Two unlabelled domain-native product-operations distractors
    # 12. relayops_webinar_pipeline_2026.csv (2,418 rows referencing Alderbrook orgs)
    topics = ["Zero-Downtime Webhook Mesh", "UK FinOps Observability", "SAML 2.0 Hardening", "Alert Noise Reduction"]
    utms = ["linkedin_uk", "partner_aws", "newsletter_q3", "direct_organic", ""]
    web_rows = []
    for k in range(2418):
        oi = int(rng.integers(0, n_orgs))
        web_rows.append({
            "registration_id": f"WEB-{10001 + k:05d}",
            "org_id": str(org_ids[oi]),
            "webinar_date": (dt.date(2026, 1, 14) + dt.timedelta(days=int(rng.integers(0, 340)))).isoformat(),
            "session_topic": str(rng.choice(topics)),
            "attended_live": int(rng.random() < 0.61),
            "watch_minutes": int(rng.integers(0, 58)),
            "utm_campaign": str(rng.choice(utms, p=[0.32, 0.24, 0.21, 0.17, 0.06])),
        })
    _write_csv(
        os.path.join(target_dir, "relayops_webinar_pipeline_2026.csv"),
        list(web_rows[0].keys()),
        web_rows,
    )

    # 13. engineering_sprint_velocity_2026.csv (1,647 rows, internal engineering squads)
    squads = ["Core-Ingest", "Billing-Platform", "Identity-Auth", "VPC-Infra", "Alerting-UI", "SDK-Python"]
    retro_notes = ["On target", "Carryover due to load test", "Unblocked dependency", ""]
    spr_rows = []
    for k in range(1647):
        s_end = dt.date(2026, 1, 16) + dt.timedelta(days=14 * int(k % 25))
        spr_rows.append({
            "sprint_record_id": f"SPR-{20001 + k:05d}",
            "squad_name": str(rng.choice(squads)),
            "cluster_region": str(rng.choice(["uk-lon-01", "uk-man-02", "uk-edi-03"])),
            "sprint_end_date": s_end.isoformat(),
            "committed_points": int(rng.integers(24, 62)),
            "completed_points": int(rng.integers(20, 58)),
            "bug_carryover_cnt": int(rng.integers(0, 9)),
            "retro_note": str(rng.choice(retro_notes, p=[0.46, 0.24, 0.24, 0.06])),
        })
    _write_csv(
        os.path.join(target_dir, "engineering_sprint_velocity_2026.csv"),
        list(spr_rows[0].keys()),
        spr_rows,
    )


def load_cut_pack(target_dir):
    """Read ONLY the serialized files in target_dir and compute all three steps from scratch."""
    # --- STEP 1: Load hierarchy, billing_ledger, bank_ar_settlements, migration_map, outage_log ---
    hier = {}
    with open(os.path.join(target_dir, "crm_account_hierarchy_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            hier[r["org_id"]] = r

    mig_mapped = set()
    with open(os.path.join(target_dir, "billing_migration_map.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            mig_mapped.add(r["legacy_v1_org_id"])

    outage_log = json.load(open(os.path.join(target_dir, "cluster_outage_incident_log_2026.json"), encoding="utf-8"))
    p1_clusters = {inc["cluster_region"] for inc in outage_log["incidents"] if inc.get("sla_credit_triggered")}

    q4_rec = defaultdict(float)
    q4_stub = defaultdict(float)
    q4_stub_days = defaultdict(int)
    q4_credit = defaultdict(float)
    q4_credit_dates = defaultdict(list)
    with open(os.path.join(target_dir, "billing_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["billing_quarter"] != "2026-Q4":
                continue
            oid = r["org_id"]
            amt = float(r["billed_amount_gbp"])
            lt = r["line_type"]
            if lt == "RECURRING_SUBSCRIPTION":
                q4_rec[oid] += amt
            elif lt == "PRORATION_STUB":
                q4_stub[oid] += amt
                q4_stub_days[oid] = int(r["days_covered"])
            elif lt == "CREDIT_ADJUSTMENT":
                q4_credit[oid] += amt
                q4_credit_dates[oid].append(r["invoice_date"])

    q4_bank = defaultdict(float)
    q4_ar_timing = set()
    with open(os.path.join(target_dir, "bank_ar_settlements_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["billing_quarter"] != "2026-Q4":
                continue
            oid = r["org_id"]
            q4_bank[oid] += float(r["settled_amount_gbp"])
            if r["ar_timing_status"] != "settled_in_quarter":
                q4_ar_timing.add(oid)

    # Identify consolidated shadow shells directly from operational evidence:
    # subsidiary under a parent carrying parent_msa_seat_pool_cap with ZERO Q4 bank wire settlement
    active_orgs = [oid for oid, r in hier.items() if r["account_status_2026q4"] == "active"]
    shadow_orgs = {
        oid for oid in active_orgs
        if hier[oid]["is_subsidiary"] == "1"
        and hier[oid]["parent_msa_seat_pool_cap"] != ""
        and q4_bank.get(oid, 0.0) <= 1e-6
    }
    standalone_sub_orgs = {
        oid for oid in active_orgs
        if hier[oid]["is_subsidiary"] == "1" and oid not in shadow_orgs
    }
    active_non_shadow = [oid for oid in active_orgs if oid not in shadow_orgs]

    org_arr_gold = {}
    for oid in active_non_shadow:
        ann = q4_rec[oid] * 4.0
        if q4_stub_days[oid] > 0:
            ann += q4_stub[oid] * (365.0 / q4_stub_days[oid])
        org_arr_gold[oid] = ann

    b0_total = sum(org_arr_gold.values()) / 1e6
    b0_ent = sum(v for oid, v in org_arr_gold.items() if hier[oid]["segment"] == "Enterprise") / 1e6
    overlap_stripped = sum(q4_rec[oid] * 4.0 for oid in shadow_orgs) / 1e6
    bank_q4_total = sum(q4_bank.values()) / 1e6

    # Step 1 rivals directly from cut files
    b0_reflex = sum((q4_rec[oid] + q4_stub[oid]) * 4.0 for oid in active_orgs) / 1e6
    b0_rig = (sum(org_arr_gold.values()) + sum(q4_rec[oid] * 4.0 for oid in shadow_orgs if oid not in mig_mapped)) / 1e6
    sla_credit_total = sum(
        -q4_credit[oid] for oid in active_non_shadow
        if hier[oid]["cluster_region"] in p1_clusters and q4_credit[oid] < 0
    ) / 1e6
    # Step 1 implied Q4 bank closure check: (rec + stub - sla_credits)
    implied_q4_cash = sum(
        q4_rec[oid] + q4_stub[oid] + (q4_credit[oid] if hier[oid]["cluster_region"] in p1_clusters else 0.0)
        for oid in active_non_shadow
    ) / 1e6

    # --- STEP 2: Load order forms, amendments JSONL, provisioning log, daily API burst log ---
    prov_by_arch = defaultdict(list)
    all_prov_lags = []
    with open(os.path.join(target_dir, "implementation_provisioning_log_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            lag = float(r["provisioning_lag_days"])
            qd = float(r["qtr_queue_depth"])
            prov_by_arch[r["deployment_arch"]].append((qd, lag, r["scheduled_quarter"]))
            all_prov_lags.append(lag)

    lag_models = {}
    for arch, pairs in prov_by_arch.items():
        X = np.column_stack([np.ones(len(pairs)), [p[0] for p in pairs]])
        y = np.array([p[1] for p in pairs])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        lag_models[arch] = beta

    ps_carveouts = {}
    break_riders = {}
    api_riders = {}
    with open(os.path.join(target_dir, "signed_enterprise_amendments.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            at = rec["amendment_type"]
            if at == "ps_ssp_carveout":
                ps_carveouts[rec["order_form_id"]] = float(rec["ps_fee_ssp_gbp"])
            elif at == "convenience_break_clause":
                break_riders[rec["order_form_id"]] = rec
            elif at == "api_ratchet_schedule":
                api_riders[rec["org_id"]] = rec

    d0_2027 = dt.date(2027, 1, 1)
    deals_q_gold = np.zeros(4)
    deals_q_cal = np.zeros(4)
    deals_q_reflex = np.zeros(4)
    deals_q_rig = np.zeros(4)
    ramps_q_gold = np.zeros(4)
    ramps_q_all = np.zeros(4)
    flat_lag = float(np.mean(all_prov_lags))

    with open(os.path.join(target_dir, "crm_order_forms_2024_2027.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ot = r["order_form_type"]
            of_id = r["order_form_id"]
            if ot == "new_logo_fy2027":
                tcv = float(r["headline_tcv_gbp"])
                term = int(r["contract_term_years"])
                ps = ps_carveouts.get(of_id, 0.0)
                rec_arr = (tcv - ps) / term
                raw_arr = tcv / term
                arch = r["deployment_arch"]
                qd = float(r["projected_qtr_queue_depth"])
                abs_d = (dt.date.fromisoformat(r["scheduled_start_date"]) - d0_2027).days
                lag = float(lag_models[arch][0] + lag_models[arch][1] * qd)
                rq = int(math.floor((abs_d + lag) / 91.0)) + 1
                if 1 <= rq <= 4:
                    deals_q_gold[rq - 1] += rec_arr
                dt_live = d0_2027 + dt.timedelta(days=int(round(abs_d + lag)))
                if dt_live.year == 2027:
                    deals_q_cal[(dt_live.month - 1) // 3] += rec_arr
                sq = int(r["scheduled_start_quarter"][-1])
                deals_q_reflex[sq - 1] += raw_arr
                rq_rig = int(math.floor((abs_d + flat_lag) / 91.0)) + 1
                if 1 <= rq_rig <= 4:
                    deals_q_rig[rq_rig - 1] += rec_arr
            elif ot == "scheduled_ramp_fy2027":
                arr = float(r["scheduled_ramp_arr_gbp"])
                rq = int(r["scheduled_start_quarter"][-1])
                ramps_q_all[rq - 1] += arr
                bc = break_riders.get(of_id)
                excluded = bool(bc and bc["has_90d_break_clause"] and bc["notice_deadline_date"] > "2026-12-31")
                if not excluded:
                    ramps_q_gold[rq - 1] += arr

    # Aggregate daily API burst log
    prod_capped_m = defaultdict(lambda: {"2026-10": 0.0, "2026-11": 0.0, "2026-12": 0.0})
    prod_raw_m = defaultdict(lambda: {"2026-10": 0.0, "2026-11": 0.0, "2026-12": 0.0})
    all_raw_m = defaultdict(lambda: {"2026-10": 0.0, "2026-11": 0.0, "2026-12": 0.0})
    with open(os.path.join(target_dir, "api_daily_burst_log_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            oid = r["org_id"]
            ym = r["usage_month"]
            val = float(r["api_calls_k"])
            all_raw_m[oid][ym] += val
            if r["environment"] == "production":
                prod_raw_m[oid][ym] += val
                cap = float(api_riders[oid]["daily_burst_waiver_cap_k"])
                prod_capped_m[oid][ym] += min(val, cap)

    ratchet_q_gold = np.zeros(4)
    ratchet_q_reflex = np.zeros(4)
    ratchet_q_rig = np.zeros(4)
    for oid, ar in api_riders.items():
        if ar["api_schedule_type"] != "COMMIT_RATCHET":
            continue
        prior = float(ar["prior_monthly_floor_k"])
        rate = float(ar["unit_rate_gbp_per_k"])
        aq = int(ar["anniversary_quarter"][-1])
        # Golden: sustained 3-month minimum of burst-capped production
        sust_min = min(prod_capped_m[oid].values())
        if sust_min >= 1.15 * prior:
            inc = (max(prior, 0.80 * sust_min) - prior) * rate * 12.0
            ratchet_q_gold[aq - 1] += inc
        # Reflex: 3-month mean of raw (prod + staging)
        mean_raw = sum(all_raw_m[oid].values()) / 3.0
        if mean_raw >= 1.15 * prior:
            inc = (max(prior, 0.80 * mean_raw) - prior) * rate * 12.0
            ratchet_q_reflex[aq - 1] += inc
        # Rigorous: 3-month mean of uncapped production booked immediately in Q1
        mean_prod = sum(prod_raw_m[oid].values()) / 3.0
        if mean_prod >= 1.15 * prior:
            inc = (max(prior, 0.80 * mean_prod) - prior) * rate * 12.0
            ratchet_q_rig[0] += inc

    n_gold = np.cumsum(deals_q_gold + ramps_q_gold + ratchet_q_gold) / 1e6
    n_cal_date = np.cumsum(deals_q_cal + ramps_q_gold + ratchet_q_gold) / 1e6
    n_reflex = np.cumsum(deals_q_reflex + ramps_q_all + ratchet_q_reflex) / 1e6
    n_rig = np.cumsum(deals_q_rig + ramps_q_all + ratchet_q_rig) / 1e6

    # --- STEP 3: Load subscription_renewals_2024_2026.csv + 2026-Q4 workspace_usage_snapshots_2024_2026.tsv ---
    hist_rows = []
    with open(os.path.join(target_dir, "subscription_renewals_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ren = int(r["renewed"])
            lr = math.log(float(r["post_renewal_arr_ratio"])) if ren == 1 else np.nan
            wh = float(r["webhook_integrations_cnt"])
            sso = float(r["sso_enforced"])
            mr = float(r["multi_region"])
            ud = float(r["seat_util_6m_delta"])
            st = float(r["sponsor_turnover"])
            et = float(r["escalated_tickets_qtr"])
            f_vec = core._feature_matrix(
                np.array([wh]), np.array([sso]), np.array([mr]),
                np.array([ud]), np.array([st]), np.array([et]),
            )[0]
            hist_rows.append([
                0.0, float(r["contract_term_years"]), float(r["gate_number"]),
                float(r["prev_gate_tenure_yrs"]), float(r["gate_tenure_yrs"]),
                float(ren), lr,
                f_vec[0], f_vec[1], f_vec[2], f_vec[3], f_vec[4], f_vec[5],
                ud, et,
            ])
    hist_arr = np.array(hist_rows, dtype=float)

    ws_q4 = {}
    with open(os.path.join(target_dir, "workspace_usage_snapshots_2024_2026.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["snapshot_quarter"] == "2026-Q4":
                ws_q4[r["org_id"]] = r

    # Active Dec-2026 non-shadow vectors
    act_oids = sorted(active_non_shadow)
    Fa_list, term_list, tp_list, tc_list, rq_list, arr_list = [], [], [], [], [], []
    for oid in act_oids:
        h = hier[oid]
        w = ws_q4[oid]
        f_vec = core._feature_matrix(
            np.array([float(w["webhook_integrations_cnt"])]),
            np.array([float(w["sso_enforced"])]),
            np.array([float(w["multi_region"])]),
            np.array([float(w["seat_util_6m_delta"])]),
            np.array([float(w["sponsor_turnover"])]),
            np.array([float(w["escalated_tickets_qtr"])]),
        )[0]
        Fa_list.append(f_vec)
        term_list.append(int(h["contract_term_years"]))
        tp_list.append(float(h["prev_gate_tenure_yrs"]))
        tc_list.append(float(h["next_gate_tenure_yrs"]))
        nq = h["next_renewal_quarter"]
        rq_list.append(int(nq[-1]) if nq.startswith("2027-Q") else 5)
        arr_list.append(org_arr_gold[oid])

    act_pack = {
        "Fa": np.array(Fa_list, dtype=float),
        "act_term_yrs": np.array(term_list, dtype=int),
        "act_t_prev": np.array(tp_list, dtype=float),
        "act_t_cur": np.array(tc_list, dtype=float),
        "act_ren_qtr": np.array(rq_list, dtype=int),
        "act_arr_weights": np.array(arr_list, dtype=float) / sum(arr_list),
    }
    fit_gold = core._fit_mixture_cure_mle(hist_arr, dist="weibull", link="logit", unpartitioned=True, l2_pen=0.0)
    ndr_gold = core._project_ndr_cure(act_pack, fit_gold)

    # Step 3 reflex (trailing seasoned 12m renewal NDR) & rigorous (tenure logit + OLS)
    h12 = hist_arr[hist_arr[:, 1] == 1.0]
    h12_seas = h12[h12[:, 2] >= 2.0]
    seas_mult = float(np.mean(np.where(h12_seas[:, 5] == 1.0, np.exp(np.nan_to_num(h12_seas[:, 6], nan=0.0)), 0.0)))
    ndr_reflex = np.array([
        float(np.sum(act_pack["act_arr_weights"] * np.where(act_pack["act_ren_qtr"] <= qn, seas_mult, 1.0)))
        for qn in (1, 2, 3, 4)
    ])

    rm = hist_arr[:, 5] == 1.0
    W_exp = np.column_stack([np.ones(rm.sum()), hist_arr[rm, 7:13]])
    beta_exp, *_ = np.linalg.lstsq(W_exp, hist_arr[rm, 6] / hist_arr[rm, 1], rcond=None)
    sig_exp = float(np.std(hist_arr[rm, 6] / hist_arr[rm, 1] - W_exp @ beta_exp))
    W_ten = np.column_stack([np.ones(len(hist_arr)), hist_arr[:, 4], hist_arr[:, 7:13]])
    res_ten = optimize.minimize(
        lambda b: -float(np.sum(hist_arr[:, 5] * np.log(np.clip(core._sigmoid(W_ten @ b), 1e-9, 1 - 1e-9))
                                + (1 - hist_arr[:, 5]) * np.log(np.clip(1 - core._sigmoid(W_ten @ b), 1e-9, 1 - 1e-9))))
                  + 0.01 * float(np.sum(b[1:] ** 2)),
        np.zeros(W_ten.shape[1]), method="BFGS",
    )
    b_ten = res_ten.x
    Wa_ten = np.column_stack([np.ones(len(act_pack["Fa"])), act_pack["act_t_cur"], act_pack["Fa"]])
    p_ren_ten = core._sigmoid(Wa_ten @ b_ten)
    Wa_exp = np.column_stack([np.ones(len(act_pack["Fa"])), act_pack["Fa"]])
    mult_ols = np.exp((Wa_exp @ beta_exp) * act_pack["act_term_yrs"] + 0.5 * (sig_exp ** 2) * act_pack["act_term_yrs"])
    ndr_rig = np.array([
        float(np.sum(act_pack["act_arr_weights"] * np.where(act_pack["act_ren_qtr"] <= qn, p_ren_ten * mult_ols, 1.0)))
        for qn in (1, 2, 3, 4)
    ])

    # Falsification check on cut pack
    h12_drop = h12[h12[:, 13] < -0.05]
    g1_sub = h12_drop[h12_drop[:, 2] == 1.0]
    g3_sub = h12_drop[h12_drop[:, 2] == 3.0]
    fals_emp = float(np.mean(g3_sub[:, 5]) - np.mean(g1_sub[:, 5]))

    def _p_cure_s(sub):
        pi = core._link_prob(fit_gold["g"][0] + sub[:, 7:13] @ fit_gold["g"][1:], "logit")
        lam = np.exp(fit_gold["b"][0] + sub[:, 7:13] @ fit_gold["b"][1:])
        sp = pi + (1.0 - pi) * core._su_latency(sub[:, 3], lam, fit_gold["k"], "weibull")
        sc = pi + (1.0 - pi) * core._su_latency(sub[:, 4], lam, fit_gold["k"], "weibull")
        return float(np.mean(sc / np.maximum(sp, 1e-12)))

    fals_gold = _p_cure_s(g3_sub) - _p_cure_s(g1_sub)

    return {
        "step1": {
            "B0_total": b0_total,
            "B0_enterprise": b0_ent,
            "overlap_stripped": overlap_stripped,
            "B0_reflex": b0_reflex,
            "B0_rigorous": b0_rig,
            "bank_q4_m": bank_q4_total,
            "implied_q4_cash_m": implied_q4_cash,
            "sla_credit_q4_m": sla_credit_total,
            "n_active_non_shadow": len(active_non_shadow),
            "n_shadow": len(shadow_orgs),
            "n_standalone_sub": len(standalone_sub_orgs),
            "n_mig_mapped": len(mig_mapped),
        },
        "step2": {
            "N_gold": {q: float(n_gold[i]) for i, q in enumerate(core.QUARTERS)},
            "N_cal_date": {q: float(n_cal_date[i]) for i, q in enumerate(core.QUARTERS)},
            "N_reflex": {q: float(n_reflex[i]) for i, q in enumerate(core.QUARTERS)},
            "N_rigorous": {q: float(n_rig[i]) for i, q in enumerate(core.QUARTERS)},
            "deals_q": [float(x / 1e6) for x in deals_q_gold],
            "ramps_q": [float(x / 1e6) for x in ramps_q_gold],
            "ratchets_q": [float(x / 1e6) for x in ratchet_q_gold],
            "lag_models": {k: [float(v[0]), float(v[1])] for k, v in lag_models.items()},
        },
        "step3": {
            "R_gold": {q: float(ndr_gold[i]) for i, q in enumerate(core.QUARTERS)},
            "R_reflex": {q: float(ndr_reflex[i]) for i, q in enumerate(core.QUARTERS)},
            "R_rigorous": {q: float(ndr_rig[i]) for i, q in enumerate(core.QUARTERS)},
            "fit": fit_gold,
            "fals_emp": fals_emp,
            "fals_gold": fals_gold,
            "n_g1": len(g1_sub),
            "n_g3": len(g3_sub),
            "n_hist_gates": len(hist_arr),
        },
        "combine": {
            "ARR_gold": {q: float(b0_total * ndr_gold[i] + n_gold[i]) for i, q in enumerate(core.QUARTERS)},
            "ARR_reflex": {q: float(b0_reflex * ndr_reflex[i] + n_reflex[i]) for i, q in enumerate(core.QUARTERS)},
            "ARR_rigorous": {q: float(b0_rig * ndr_rig[i] + n_rig[i]) for i, q in enumerate(core.QUARTERS)},
        },
    }


def _build_golden_xlsx(path, figs):
    """Build authentic 5-sheet Excel launch/covenant workbook strictly from figures.json."""
    wb = openpyxl.Workbook()
    # Styles
    f_title = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    f_sub = Font(name="Calibri", size=10, italic=True, color="1F3864")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1F3864")
    f_norm = Font(name="Calibri", size=10, color="111111")
    f_call = Font(name="Calibri", size=11, bold=True, color="0F5132")

    fill_navy = PatternFill("solid", fgColor="1F3864")
    fill_sub = PatternFill("solid", fgColor="D9E1F2")
    fill_zebra = PatternFill("solid", fgColor="F5F7FA")
    fill_win = PatternFill("solid", fgColor="D1E7DD")
    thin = Side(style="thin", color="CCCCCC")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_banner(ws, text, max_col):
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
        c = ws.cell(1, 1, text)
        c.font = f_title
        c.fill = fill_navy
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[1].height = 26

    # Sheet 1: Executive Covenant Summary
    ws1 = wb.active
    ws1.title = "Executive Covenant Summary"
    _style_banner(ws1, "Alderbrook Systems Ltd -- Series C Tranche B Covenant ARR Forecast (As-of 31 Dec 2026)", 7)
    ws1["A3"] = "Milestone Crossing Call"
    ws1["A3"].font = f_bold
    ws1["B3"] = figs["call"]
    ws1["B3"].font = f_call
    ws1["B3"].fill = fill_win
    ws1["C3"] = "Projected Crossing ARR (GBP M)"
    ws1["C3"].font = f_bold
    ws1["D3"] = "='Quarterly ARR Trajectory'!E7"
    ws1["D3"].number_format = "#,##0.00"
    ws1["D3"].font = f_call
    ws1["D3"].fill = fill_win
    ws1["E3"] = "Honest Range (GBP M)"
    ws1["E3"].font = f_bold
    ws1["F3"] = f"{figs['q3_range_gbp_m'][0]:.2f} to {figs['q3_range_gbp_m'][1]:.2f}"
    ws1["F3"].font = f_bold

    ws1["A5"] = "Quarterly Recognized Contracted Net ARR Trajectory vs GBP 42.00M Series C Covenant Milestone"
    ws1["A5"].font = f_sub

    hdr1 = ["FY2027 Quarter", "Opening Base B0 (GBP M)", "Cumulative NDR R_net", "Recognized Additions N (GBP M)", "Projected Net ARR (GBP M)", "Covenant Milestone (GBP M)", "Headroom / (Shortfall) (GBP M)"]
    for ci, h in enumerate(hdr1, 1):
        cell = ws1.cell(6, ci, h)
        cell.font = f_hdr
        cell.fill = fill_navy
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = bdr
    ws1.row_dimensions[6].height = 24

    for idx, q in enumerate(core.QUARTERS):
        r = 7 + idx
        t_row = 5 + idx
        vals = [
            q,
            f"='Quarterly ARR Trajectory'!B{t_row}",
            f"='Quarterly ARR Trajectory'!C{t_row}",
            f"='Quarterly ARR Trajectory'!D{t_row}",
            f"='Quarterly ARR Trajectory'!E{t_row}",
            f"='Quarterly ARR Trajectory'!F{t_row}",
            f"=E{r}-F{r}",
        ]
        fmts = ["@", "#,##0.00", "0.0000", "#,##0.00", "#,##0.00", "#,##0.00", "+#,##0.00;(#,##0.00);0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), 1):
            c = ws1.cell(r, ci, v)
            c.number_format = nf
            c.border = bdr
            c.font = f_call if q == "2027-Q3" else f_norm
            if q == "2027-Q3":
                c.fill = fill_win
            elif idx % 2 == 1:
                c.fill = fill_zebra
            c.alignment = Alignment(horizontal="center" if ci == 1 else "right")

    ws1["A13"] = "Key Component Summary (Independent Analytical Pillars)"
    ws1["A13"].font = f_sub
    comp_rows = [
        ("Reconciled 31 Dec 2026 Opening Base ARR (B0)", "='Opening ARR Reconciliation'!C10", "#,##0.00", "GBP M (Enterprise GBP 14.71M; stripped shadow overlap GBP 3.05M)"),
        ("Q3 Cumulative Recognized Contracted Additions", "='Contracted Additions & Ratchets'!E7", "#,##0.00", "GBP M (Q4 cumulative GBP 14.80M)"),
        ("Q3 Cumulative Installed-Base Net Dollar Retention", "='Installed-Base Retention'!E7", "0.0000", "Ratio (Q4 cumulative 0.8712x across 12m/24m/36m walls)"),
        ("Q4 2026 Bank Wire Cash Settlement Closure", "='Opening ARR Reconciliation'!C13", "#,##0.00", "GBP M exact tie-out to bank_ar_settlements_2026.csv"),
    ]
    for idx, (lbl, fml, nf, note) in enumerate(comp_rows):
        r = 14 + idx
        ws1.cell(r, 1, lbl).font = f_bold
        ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        c = ws1.cell(r, 3, fml)
        c.number_format = nf
        c.font = f_bold
        ws1.merge_cells(start_row=r, start_column=4, end_row=r, end_column=7)
        ws1.cell(r, 4, note).font = f_norm

    # Chart on Sheet 1
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "FY2027 Quarterly Recognized Contracted Net ARR vs GBP 42.00M Milestone"
    chart.y_axis.title = "GBP Millions"
    chart.x_axis.title = "FY2027 Quarter"
    data_ref = Reference(ws1, min_col=5, max_col=6, min_row=6, max_row=10)
    cats_ref = Reference(ws1, min_col=1, min_row=7, max_row=10)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.height = 9.5
    chart.width = 16.5
    ws1.add_chart(chart, "A19")

    # Sheet 2: Opening ARR Reconciliation
    ws2 = wb.create_sheet("Opening ARR Reconciliation")
    _style_banner(ws2, "Step 1: Reconciled 31 December 2026 Installed-Base Opening ARR (B0)", 5)
    hdr2 = ["Reconciliation Component", "Count / Basis", "Amount (GBP M)", "Band (GBP M)", "Operational Source / Verification"]
    for ci, h in enumerate(hdr2, 1):
        c = ws2.cell(4, ci, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = bdr
    s1 = figs["step1"]
    rec_lines = [
        ("Raw Active Q4 2026 Billed Run-Rate (4x Gross Q4)", f"{s1['n_active_non_shadow'] + s1['n_shadow']} active billing rows", s1["B0_reflex"], "-", "billing_ledger_2024_2026.csv (includes 74 legacy v1 shadow shells)"),
        ("Less: Automated-Crosswalk Mapped Shadow Shells", f"{s1['n_mig_mapped']} mapped shells", -round(s1["B0_reflex"] - s1["B0_rigorous"], 4), "-", "billing_migration_map.csv (32% coverage only)"),
        ("Less: Unmapped Consolidated Parent-MSA Shadow Shells", f"{s1['n_shadow'] - s1['n_mig_mapped']} unmapped shells", -round(s1["overlap_stripped"] - (s1["B0_reflex"] - s1["B0_rigorous"]), 4), "-", "crm_account_hierarchy_2026.csv + zero cash in bank_ar_settlements_2026.csv"),
        ("Total Double-Counted Shadow-Shell ARR Stripped", f"{s1['n_shadow']} consolidated shells", s1["overlap_stripped"], f"{s1['bands']['overlap'][0]:.2f} to {s1['bands']['overlap'][1]:.2f}", "Total consolidated parent-child billing overlap removed"),
        ("Plus: Exact 365-Day Mid-December Proration Annualization Adj.", "92 mid-Dec stubs", round(s1["B0_total"] - (s1["B0_reflex"] - s1["overlap_stripped"]), 4), "-", "(billed_stub / days_covered) * 365 vs 4x Q4 stub"),
        ("Reconciled 31 Dec 2026 Opening Base ARR (B0)", f"{s1['n_active_non_shadow']} active non-shadow orgs", "=C5-C8+C9", f"{s1['bands']['B0_total'][0]:.2f} to {s1['bands']['B0_total'][1]:.2f}", "Series C Covenant Opening Base ARR (B0)"),
        ("  of which: Reconciled Enterprise Segment Opening ARR", "Enterprise parents + 73 standalone subs", s1["B0_enterprise"], f"{s1['bands']['B0_enterprise'][0]:.2f} to {s1['bands']['B0_enterprise'][1]:.2f}", "Retains 73 independently settled standalone subsidiaries"),
        ("Memo: One-Time P1 SLA Outage Credits (uk-man-02, Excluded)", "371 active uk-man-02 accounts", s1["sla_credit_q4_m"], "-", "cluster_outage_incident_log_2026.json (INC-2026-1114); excluded from ARR"),
        ("Q4 2026 Settled Bank Wire Cash Closure", "Exact bank settlement tie-out", s1["bank_q4_m"], "-", "Exact match to bank_ar_settlements_2026.csv (GBP 8.9452M)"),
    ]
    for idx, (lbl, cnt, amt, bnd, src) in enumerate(rec_lines):
        r = 5 + idx
        is_tot = idx in (3, 5)
        for ci, val in enumerate((lbl, cnt, amt, bnd, src), 1):
            c = ws2.cell(r, ci, val)
            c.border = bdr
            c.font = f_bold if is_tot else f_norm
            if is_tot:
                c.fill = fill_sub
            if ci == 3:
                c.number_format = "#,##0.0000"
                c.alignment = Alignment(horizontal="right")

    # Sheet 3: Contracted Additions & Ratchets
    ws3 = wb.create_sheet("Contracted Additions & Ratchets")
    _style_banner(ws3, "Step 2: FY2027 Contractually Recognized New-Logo, Ramp & API Ratchet Additions", 7)
    hdr3 = ["FY2027 Quarter", "New-Logo Provisioned-Live (GBP M)", "Binding Multi-Year Ramps (GBP M)", "Qualifying API Ratchets (GBP M)", "Cumulative Recognized N(q) (GBP M)", "Band (GBP M)", "Planned Queue Depth"]
    for ci, h in enumerate(hdr3, 1):
        c = ws3.cell(4, ci, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = bdr
    s2 = figs["step2"]
    for idx, q in enumerate(core.QUARTERS):
        r = 5 + idx
        cum_fml = f"=SUM(B5:D5)" if idx == 0 else f"=E{r-1}+SUM(B{r}:D{r})"
        vals = [
            q,
            round(s2["deals_q"][idx], 4),
            round(s2["ramps_q"][idx], 4),
            round(s2["ratchets_q"][idx], 4),
            cum_fml,
            f"{s2['bands'][q][0]:.2f} to {s2['bands'][q][1]:.2f}",
            figs["pinned_inputs"]["fy27_queue_depth"][idx],
        ]
        for ci, v in enumerate(vals, 1):
            c = ws3.cell(r, ci, v)
            c.border = bdr
            c.font = f_bold if ci == 5 else f_norm
            if ci in (2, 3, 4, 5):
                c.number_format = "#,##0.0000"
                c.alignment = Alignment(horizontal="right")
            elif ci in (1, 7):
                c.alignment = Alignment(horizontal="center")

    ws3["A11"] = "Fitted Empirical Provisioning Lag Models (implementation_provisioning_log_2024_2026.csv, n = 1,142)"
    ws3["A11"].font = f_sub
    for ci, h in enumerate(["Deployment Architecture", "Intercept (days)", "Queue Slope (days / concurrent project)"], 1):
        c = ws3.cell(12, ci, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = bdr
    for idx, arch in enumerate(("standard_cloud", "sso_onprem_bridge", "dedicated_uk_vpc")):
        r = 13 + idx
        b0_a, b1_a = s2["lag_models"][arch]
        ws3.cell(r, 1, arch).border = bdr
        c1 = ws3.cell(r, 2, round(b0_a, 3))
        c1.number_format = "0.000"
        c1.border = bdr
        c2 = ws3.cell(r, 3, round(b1_a, 4))
        c2.number_format = "0.0000"
        c2.border = bdr

    # Sheet 4: Installed-Base Retention
    ws4 = wb.create_sheet("Installed-Base Retention")
    _style_banner(ws4, "Step 3: FY2027 Installed-Base Cumulative Net Dollar Retention (Unpartitioned 6-Feature Mixture-Cure MLE)", 6)
    hdr4 = ["FY2027 Quarter", "Trailing 12m Seasoned NDR (Shortcut)", "Tenure Logit + OLS (Rival)", "Golden Mixture-Cure R_net(q)", "Band (Ratio)", "Incremental Qtr Erosion"]
    for ci, h in enumerate(hdr4, 1):
        c = ws4.cell(4, ci, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = bdr
    s3 = figs["step3"]
    for idx, q in enumerate(core.QUARTERS):
        r = 5 + idx
        eros_fml = f"=D{r}-1" if idx == 0 else f"=D{r}-D{r-1}"
        vals = [
            q,
            round(s3["R_reflex"][q], 4),
            round(s3["R_rigorous"][q], 4),
            round(s3["R_gold"][q], 4),
            f"{s3['bands'][q][0]:.4f} to {s3['bands'][q][1]:.4f}",
            eros_fml,
        ]
        for ci, v in enumerate(vals, 1):
            c = ws4.cell(r, ci, v)
            c.border = bdr
            c.font = f_bold if ci == 4 else f_norm
            if ci in (2, 3, 4, 6):
                c.number_format = "0.0000"
                c.alignment = Alignment(horizontal="right")
            elif ci == 1:
                c.alignment = Alignment(horizontal="center")

    ws4["A11"] = "Historical Screening Verification (2024-2026 12m Gate-3 minus Gate-1 on seat_util_6m_delta < -0.05)"
    ws4["A11"].font = f_sub
    ver_rows = [
        ("Observed Historical Screening Jump (n_g1=1064, n_g3=197)", s3["fals_emp"]),
        ("Golden Unpartitioned 6-Feature Mixture-Cure MLE Prediction", s3["fals_gold"]),
        ("Weibull PH (No Cure) Prediction", figs["refutations"]["weibull_ph_nocure"]),
        ("Discrete-Time Tenure Logistic Regression Prediction", figs["refutations"]["rigorous_tenure_logit"]),
        ("Trailing Flat 12m Seasoned NDR Prediction", 0.0),
    ]
    for idx, (lbl, val) in enumerate(ver_rows):
        r = 12 + idx
        ws4.cell(r, 1, lbl).border = bdr
        c = ws4.cell(r, 2, round(val, 4))
        c.number_format = "+0.0000;-0.0000;0.0000"
        c.border = bdr

    # Sheet 5: Quarterly ARR Trajectory
    ws5 = wb.create_sheet("Quarterly ARR Trajectory")
    _style_banner(ws5, "Combined FY2027 Quarterly Recognized Contracted Net ARR Schedule", 7)
    hdr5 = ["FY2027 Quarter", "Opening Base B0 (GBP M)", "Cumulative NDR R_net(q)", "Recognized Additions N(q) (GBP M)", "Projected Net ARR (GBP M)", "Milestone (GBP M)", "Covenant Status"]
    for ci, h in enumerate(hdr5, 1):
        c = ws5.cell(4, ci, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = bdr
    for idx, q in enumerate(core.QUARTERS):
        r = 5 + idx
        vals = [
            q,
            "='Opening ARR Reconciliation'!C10",
            f"='Installed-Base Retention'!D{r}",
            f"='Contracted Additions & Ratchets'!E{r}",
            f"=B{r}*C{r}+D{r}",
            42.0,
            f'=IF(E{r}>=F{r},"Covenant Reached","Below Milestone")',
        ]
        fmts = ["@", "#,##0.0000", "0.0000", "#,##0.0000", "#,##0.0000", "#,##0.00", "@"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), 1):
            c = ws5.cell(r, ci, v)
            c.number_format = nf
            c.border = bdr
            c.font = f_call if q == "2027-Q3" else f_norm
            if q == "2027-Q3":
                c.fill = fill_win
            c.alignment = Alignment(horizontal="center" if ci in (1, 7) else "right")

    # Auto-fit column widths across all 5 tabs
    for ws in wb.worksheets:
        ws.views.sheetView[0].showGridLines = True
        for col in ws.columns:
            col_idx = col[0].column
            max_len = 12
            for cell in col:
                if cell.row == 1:
                    continue
                v = str(cell.value or "")
                if v.startswith("="):
                    max_len = max(max_len, 16)
                else:
                    max_len = max(max_len, min(46, len(v) + 3))
            ws.column_dimensions[get_column_letter(col_idx)].width = max_len

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Joe Pearson",
        last_by="Joe Pearson",
        created="2027-01-05T10:12:00Z",
        modified="2027-01-06T14:38:00Z",
        title="Alderbrook Systems FY2027 Series C ARR Covenant Model",
        excel=True,
        company=ORG_NAME,
    )


def _build_golden_docx(path, figs):
    """Build authentic executive Series C lender covenant forecast brief (.docx) strictly from figures.json."""
    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.90)
        sec.right_margin = Inches(0.90)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x1E, 0x1E, 0x1E)

    h = doc.add_heading("Alderbrook Systems Ltd: FY2027 Series C Tranche B ARR Covenant Forecast Brief", level=1)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

    meta = doc.add_paragraph()
    meta.add_run("To: ").bold = True
    meta.add_run("Series C Facility Agent & Alderbrook Board Commercial Committee\n")
    meta.add_run("From: ").bold = True
    meta.add_run("Joe Pearson (Lead Product Analytics Manager) and Anna Thomas (VP Finance & Commercial Planning)\n")
    meta.add_run("Date: ").bold = True
    meta.add_run("6 January 2027  |  Reporting Baseline: 31 December 2026  |  Currency: GBP")

    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    comb = figs["combine"]

    doc.add_heading("1. Executive Covenant Call and FY2027 Quarterly Trajectory", level=2)
    p = doc.add_paragraph()
    p.add_run("Projected Milestone Crossing Quarter: 2027-Q3. ").bold = True
    p.add_run(
        f"Across the active RelayOps subscription book as of 31 December 2026, Alderbrook Systems Ltd is projected to "
        f"first reach the GBP 42.00M Series C Tranche B Recognized Contracted Net ARR covenant milestone in 2027-Q3 at "
        f"GBP {comb['ARR_gold']['2027-Q3']:.2f}M (honest methodological range GBP {figs['q3_range_gbp_m'][0]:.2f}M to "
        f"GBP {figs['q3_range_gbp_m'][1]:.2f}M, clearing the GBP 42.00M threshold by GBP {comb['ARR_gold']['2027-Q3'] - 42.0:.2f}M). "
        f"Quarter-end Recognized Contracted Net ARR remains below the covenant threshold in 2027-Q1 (GBP {comb['ARR_gold']['2027-Q1']:.2f}M) "
        f"and 2027-Q2 (GBP {comb['ARR_gold']['2027-Q2']:.2f}M) before crossing cleanly in 2027-Q3 and finishing FY2027 at "
        f"GBP {comb['ARR_gold']['2027-Q4']:.2f}M in 2027-Q4."
    )

    tbl = doc.add_table(rows=5, cols=6)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["FY2027 Quarter", "Opening Base B0 (GBP M)", "Installed-Base NDR", "Contracted Additions (GBP M)", "Net ARR (GBP M)", "vs GBP 42.00M"]
    for ci, text in enumerate(headers):
        cell = tbl.rows[0].cells[ci]
        cell.text = text
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for idx, q in enumerate(core.QUARTERS):
        row = tbl.rows[idx + 1].cells
        arr_v = comb["ARR_gold"][q]
        row[0].text = q
        row[1].text = f"{s1['B0_total']:.2f}"
        row[2].text = f"{s3['R_gold'][q]:.4f}"
        row[3].text = f"{s2['N_gold'][q]:.2f}"
        row[4].text = f"{arr_v:.2f}"
        row[5].text = f"{arr_v - 42.0:+.2f}"

    doc.add_heading("2. Reconciled 31 December 2026 Opening Base ARR (B0)", level=2)
    doc.add_paragraph(
        f"Reconciling the 2026-Q4 billing ledger against corporate parent MSA seat-pool entitlements, persistent SSO directory "
        f"domains, settled bank wires (exact Q4 recurring cash closure of GBP {s1['bank_q4_m']:.4f}M), and the 14-15 November 2026 "
        f"uk-man-02 P1 outage log establishes Opening Base ARR B0 at GBP {s1['B0_total']:.2f}M across {s1['n_active_non_shadow']:,} "
        f"active non-shadow organisations (Enterprise segment GBP {s1['B0_enterprise']:.2f}M). Reconciling unmapped Billing v1 "
        f"subsidiary shells strips GBP {s1['overlap_stripped']:.2f}M of double-counted parent-child recurring revenue across "
        f"{s1['n_shadow']} consolidated shadow shells (only {s1['n_mig_mapped']} of which appeared in billing_migration_map.csv), "
        f"while retaining all {s1['n_standalone_sub']} independently billed standalone subsidiaries and excluding GBP {s1['sla_credit_q4_m']:.2f}M "
        f"of one-time P1 SLA credits from reducing Contracted ARR."
    )

    doc.add_heading("3. FY2027 Contractually Recognized Additions (N_contracted)", level=2)
    doc.add_paragraph(
        f"Applying the Series C covenant memo and Enterprise Order Form commercial rules across all 518 FY2027 new-logo order forms, "
        f"248 multi-year ramp schedules, 248 API-tiered accounts, and 1,142 historical implementation deployments yields cumulative "
        f"FY2027 Recognized Contracted Additions of GBP {s2['N_gold']['2027-Q1']:.2f}M in Q1, GBP {s2['N_gold']['2027-Q2']:.2f}M in Q2, "
        f"GBP {s2['N_gold']['2027-Q3']:.2f}M in Q3, and GBP {s2['N_gold']['2027-Q4']:.2f}M in Q4. Carving out bundled non-recurring "
        f"implementation fees, excluding multi-year ramps with unwaived 90-day break clauses beyond 31 December 2026, shifting new-logo "
        f"recognition by empirical architecture-and-queue provisioning lead times (standard_cloud, sso_onprem_bridge, dedicated_uk_vpc), "
        f"and restricting API ratchets to COMMIT_RATCHET accounts meeting the sustained 3-month minimum production threshold (burst-capped, "
        f"staging-excluded) eliminates premature Q1/Q2 booking inflation."
    )

    doc.add_heading("4. FY2027 Installed-Base Net Dollar Retention Path (R_net)", level=2)
    doc.add_paragraph(
        f"Forecasting the reconciled 31 December 2026 installed base across maturing 12-month, 24-month, and first-time 36-month "
        f"renewal walls using an unpartitioned six-feature Joint Mixture-Cure Renewal-Gate & Expansion model yields cumulative "
        f"installed-base Net Dollar Retention of {s3['R_gold']['2027-Q1']:.4f} in 2027-Q1, {s3['R_gold']['2027-Q2']:.4f} in 2027-Q2, "
        f"{s3['R_gold']['2027-Q3']:.4f} in 2027-Q3, and {s3['R_gold']['2027-Q4']:.4f} in 2027-Q4. On observable 2024-2026 12-month "
        f"contracts with >5 pp seat-utilization contraction (n_g1 = {s3['n_g1']}, n_g3 = {s3['n_g3']}), the fitted model reproduces "
        f"the empirical +{s3['fals_emp'] * 100:.2f} pp Gate-3 minus Gate-1 renewal-survival screening jump (+{s3['fals_gold'] * 100:.2f} pp "
        f"predicted), capturing why the unscreened 2024 36-month cohort drags first-half retention below seasoned 12-month averages."
    )

    doc.add_heading("5. Covenant Headroom and Methodological Stability", level=2)
    doc.add_paragraph(
        f"Across twelve coupled estimation and reconciliation sensitivity checks (varying proration day-count 360/364/365/365.25, "
        f"AR timing haircuts, provisioning regression windows/L1 medians, and Weibull/log-logistic/log-normal/probit/cloglog/Huber/bootstrap "
        f"Mixture-Cure specifications), 2027-Q2 ARR remains bounded between GBP {figs['q2_range_gbp_m'][0]:.2f}M and GBP {figs['q2_range_gbp_m'][1]:.2f}M "
        f"(well below GBP 42.00M) while 2027-Q3 ARR clears GBP 42.00M in all twelve cases (GBP {figs['q3_range_gbp_m'][0]:.2f}M to "
        f"GBP {figs['q3_range_gbp_m'][1]:.2f}M). Supporting schedules and live formulas are provided in alderbrook_fy2027_arr_model.xlsx."
    )

    doc.save(path)
    postprocess.normalize_docx(
        path,
        creator="Joe Pearson",
        last_by="Anna Thomas",
        created="2027-01-05T15:24:00Z",
        modified="2027-01-06T16:12:00Z",
        revision=4,
        total_time=145,
        seed=4042027,
        title="Alderbrook Systems FY2027 Series C ARR Covenant Forecast Brief",
        company=ORG_NAME,
    )


def main():
    if os.path.exists(TARGET_DIR):
        shutil.rmtree(TARGET_DIR)
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(TARGET_DIR, exist_ok=True)
    os.makedirs(GOLDEN_DIR, exist_ok=True)

    db, s1_core, s2_core, s3_core, spec = core.build_core_spec(core.SEED)
    _build_documents(TARGET_DIR, db)
    _build_pack_tables(TARGET_DIR, db)

    # Load back from cut pack ONLY to verify 100% end-to-end reproducibility!
    cut = load_cut_pack(TARGET_DIR)

    # Assert cut pack matches core.py tightly
    assert abs(cut["step1"]["B0_total"] - s1_core["golden"]["B0"]) < 1e-3, f"B0 drift: {cut['step1']['B0_total']} vs {s1_core['golden']['B0']}"
    assert abs(cut["step1"]["B0_enterprise"] - s1_core["golden"]["B0_ent"]) < 1e-3
    assert abs(cut["step1"]["overlap_stripped"] - s1_core["golden"]["overlap"]) < 1e-3
    for q in core.QUARTERS:
        assert abs(cut["step2"]["N_gold"][q] - s2_core["golden"][q]) < 2e-3, f"Step 2 drift {q}: {cut['step2']['N_gold'][q]} vs {s2_core['golden'][q]}"
        assert abs(cut["step3"]["R_gold"][q] - s3_core["golden"][q]) < 2e-3, f"Step 3 drift {q}: {cut['step3']['R_gold'][q]} vs {s3_core['golden'][q]}"

    # Assemble bands (3% floor around cut golden, strictly enclosing core family!)
    def _band(val, fam_vals):
        lo = min(val * 0.97, min(fam_vals))
        hi = max(val * 1.03, max(fam_vals))
        return [round(lo, 4), round(hi, 4)]

    q2_fam = spec["members"]["2027-Q2"]["family"]
    q3_fam = spec["members"]["2027-Q3"]["family"]

    figures = {
        "call": "2027-Q3",
        "rejected_quarters": ["2027-Q1", "2027-Q2", "2027-Q4", "No FY2027 Trigger"],
        "milestone_gbp_m": 42.0,
        "q2_range_gbp_m": [round(min(q2_fam), 2), round(max(q2_fam), 2)],
        "q3_range_gbp_m": [round(min(q3_fam), 2), round(max(q3_fam), 2)],
        "pinned_inputs": {
            "milestone_gbp_m": 42.0,
            "day_count_basis": 365,
            "break_clause_days": 90,
            "ratchet_trigger_pct": 15,
            "ratchet_reset_pct": 80,
            "fy27_queue_depth": [int(x) for x in db["fy27_queue_depth"]],
            "n_orgs_existing": int(db["n_orgs"]),
            "n_deals_fy27": int(db["n_prospective_orgs"]),
            "n_ramps": int(len(db["ramp_arr_gbp"])),
            "n_api_contracts": int(len(db["api_orgs"])),
            "n_commit_ratchet": int(np.sum(db["api_is_ratchet"])),
            "n_flex_cap": int(np.sum(~db["api_is_ratchet"])),
            "n_hist_prov": int(len(db["hist_prov_lag_days"])),
            "n_hist_renewals": int(cut["step3"]["n_hist_gates"]),
            "n_proration_stubs": int(np.sum(db["proration_stub_days"] > 0)),
            "n_sla_credits": int(np.sum(db["sla_credit_has"])),
        },
        "step1": {
            "B0_total": round(cut["step1"]["B0_total"], 4),
            "B0_enterprise": round(cut["step1"]["B0_enterprise"], 4),
            "overlap_stripped": round(cut["step1"]["overlap_stripped"], 4),
            "B0_reflex": round(cut["step1"]["B0_reflex"], 4),
            "B0_rigorous": round(cut["step1"]["B0_rigorous"], 4),
            "B0_generous": round(s1_core["routes"]["generous"]["B0"], 4),
            "B0_one_fact": round(s1_core["routes"]["one_fact"]["B0"], 4),
            "bank_q4_m": round(cut["step1"]["bank_q4_m"], 4),
            "implied_q4_cash_m": round(cut["step1"]["implied_q4_cash_m"], 4),
            "sla_credit_q4_m": round(cut["step1"]["sla_credit_q4_m"], 4),
            "n_active_non_shadow": cut["step1"]["n_active_non_shadow"],
            "n_shadow": cut["step1"]["n_shadow"],
            "n_standalone_sub": cut["step1"]["n_standalone_sub"],
            "n_mig_mapped": cut["step1"]["n_mig_mapped"],
            "bands": {
                "B0_total": _band(cut["step1"]["B0_total"], s1_core["family"]["B0"]),
                "B0_enterprise": _band(cut["step1"]["B0_enterprise"], s1_core["family"]["B0_ent"]),
                "overlap": _band(cut["step1"]["overlap_stripped"], s1_core["family"]["overlap"]),
            },
        },
        "step2": {
            "N_gold": {q: round(v, 4) for q, v in cut["step2"]["N_gold"].items()},
            "N_cal_date": {q: round(v, 4) for q, v in cut["step2"]["N_cal_date"].items()},
            "N_reflex": {q: round(v, 4) for q, v in cut["step2"]["N_reflex"].items()},
            "N_rigorous": {q: round(v, 4) for q, v in cut["step2"]["N_rigorous"].items()},
            "deals_q": [round(x, 4) for x in cut["step2"]["deals_q"]],
            "ramps_q": [round(x, 4) for x in cut["step2"]["ramps_q"]],
            "ratchets_q": [round(x, 4) for x in cut["step2"]["ratchets_q"]],
            "lag_models": {k: [round(v[0], 3), round(v[1], 4)] for k, v in cut["step2"]["lag_models"].items()},
            "bands": {q: _band(cut["step2"]["N_gold"][q], s2_core["family"][q]) for q in core.QUARTERS},
        },
        "step3": {
            "R_gold": {q: round(v, 4) for q, v in cut["step3"]["R_gold"].items()},
            "R_reflex": {q: round(v, 4) for q, v in cut["step3"]["R_reflex"].items()},
            "R_rigorous": {q: round(v, 4) for q, v in cut["step3"]["R_rigorous"].items()},
            "R_weibull_ph": {q: round(v, 4) for q, v in s3_core["routes"]["one_fact"].items()},
            "fals_emp": round(cut["step3"]["fals_emp"], 4),
            "fals_emp_pp": round(cut["step3"]["fals_emp"] * 100.0, 2),
            "fals_gold": round(cut["step3"]["fals_gold"], 4),
            "fals_gold_pp": round(cut["step3"]["fals_gold"] * 100.0, 2),
            "n_g1": cut["step3"]["n_g1"],
            "n_g3": cut["step3"]["n_g3"],
            "fit_params": {
                "g": [round(float(x), 3) for x in cut["step3"]["fit"]["g"]],
                "b": [round(float(x), 3) for x in cut["step3"]["fit"]["b"]],
                "k": round(float(cut["step3"]["fit"]["k"]), 3),
                "mu_e": round(float(cut["step3"]["fit"]["mu_e"]), 3),
                "mu_s": round(float(cut["step3"]["fit"]["mu_s"]), 3),
                "sd_e": round(float(cut["step3"]["fit"]["sd_e"]), 3),
                "sd_s": round(float(cut["step3"]["fit"]["sd_s"]), 3),
            },
            "bands": {q: _band(cut["step3"]["R_gold"][q], s3_core["family"][q]) for q in core.QUARTERS},
        },
        "combine": {
            "ARR_gold": {q: round(v, 3) for q, v in cut["combine"]["ARR_gold"].items()},
            "ARR_reflex": {q: round(v, 3) for q, v in cut["combine"]["ARR_reflex"].items()},
            "ARR_rigorous": {q: round(v, 3) for q, v in cut["combine"]["ARR_rigorous"].items()},
            "ARR_generous": {q: round(spec["run_routes"]["generous"][q], 3) for q in core.QUARTERS},
            "ARR_calibrated": {q: round(spec["run_routes"]["calibrated"][q], 3) for q in core.QUARTERS},
            "ARR_cutoff": {q: round(spec["run_routes"]["cutoff"][q], 3) for q in core.QUARTERS},
            "q3_headroom_gbp_m": round(cut["combine"]["ARR_gold"]["2027-Q3"] - 42.0, 2),
            "q2_shortfall_gbp_m": round(42.0 - cut["combine"]["ARR_gold"]["2027-Q2"], 2),
        },
        "refutations": {
            "weibull_ph_nocure": round(s3_core["falsification"]["rivals"]["weibull_ph_nocure"], 4),
            "weibull_ph_nocure_pp": round(s3_core["falsification"]["rivals"]["weibull_ph_nocure"] * 100.0, 2),
            "rigorous_tenure_logit": round(s3_core["falsification"]["rivals"]["rigorous_tenure_logit"], 4),
            "rigorous_tenure_logit_pp": round(s3_core["falsification"]["rivals"]["rigorous_tenure_logit"] * 100.0, 2),
            "generous_nocure": round(s3_core["falsification"]["rivals"]["generous_nocure"], 4),
            "generous_nocure_pp": round(s3_core["falsification"]["rivals"]["generous_nocure"] * 100.0, 2),
            "reflex_flat": 0.0,
        },
        "valid_route_examples": {
            "loglogistic_q4_ndr": round(s3_core["family"]["2027-Q4"][3], 4),
            "lognormal_q4_ndr": round(s3_core["family"]["2027-Q4"][4], 4),
            "probit_q4_ndr": round(s3_core["family"]["2027-Q4"][5], 4),
            "cloglog_q4_ndr": round(s3_core["family"]["2027-Q4"][6], 4),
            "huber_q4_ndr": round(s3_core["family"]["2027-Q4"][7], 4),
            "partitioned_q4_ndr": round(s3_core["family"]["2027-Q4"][8], 4),
            "l2_040_q4_ndr": round(s3_core["family"]["2027-Q4"][2], 4),
        },
        "diagnostics_constants": {
            "util_drop_thresh_pp": 5,
            "util_drop_thresh": -0.05,
            "n_variants": 12,
            "n_unpartitioned_variants": 10,
            "n_partitioned_variants": 2,
            "day_count_alt_360": 360,
            "day_count_alt_364": 364,
            "day_count_alt_36525": 365.25,
            "l2_010": 0.10,
            "l2_040": 0.40,
            "crosswalk_pct": 32,
            "ratchet_reset_frac": 0.80,
            "fals_gap_pp": 1.76,
            "qtr_days_91": 91,
            "util_window_months": 6,
            "b0_bank_int": 8,
            "n_unmapped_shadow": 50,
            "n_reflex_q4_int": 19,
            "n_rig_q2_int": 6,
            "n_rig_q3_int": 13,
            "arr_reflex_q2_int": 45,
        },
        "R1_opening_arr": {"total": round(cut["step1"]["B0_total"], 4), "enterprise": round(cut["step1"]["B0_enterprise"], 4)},
        "R2_overlap_stripped": round(cut["step1"]["overlap_stripped"], 4),
        "R3_additions_h1": {"2027-Q1": round(cut["step2"]["N_gold"]["2027-Q1"], 4), "2027-Q2": round(cut["step2"]["N_gold"]["2027-Q2"], 4)},
        "R4_additions_h2": {"2027-Q3": round(cut["step2"]["N_gold"]["2027-Q3"], 4), "2027-Q4": round(cut["step2"]["N_gold"]["2027-Q4"], 4)},
        "R5_ndr_h1": {"2027-Q1": round(cut["step3"]["R_gold"]["2027-Q1"], 4), "2027-Q2": round(cut["step3"]["R_gold"]["2027-Q2"], 4)},
        "R6_ndr_h2": {"2027-Q3": round(cut["step3"]["R_gold"]["2027-Q3"], 4), "2027-Q4": round(cut["step3"]["R_gold"]["2027-Q4"], 4)},
        "R7_call": "2027-Q3",
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)

    # Emit effort.json matching effort.py v6 schema
    b1_t = figures["step1"]["bands"]["B0_total"]
    b1_e = figures["step1"]["bands"]["B0_enterprise"]
    b1_o = figures["step1"]["bands"]["overlap"]
    b2 = figures["step2"]["bands"]
    b3 = figures["step3"]["bands"]

    # Naive quick-pass NDR: average of non-blank post_renewal_arr_ratio ignoring churned rows
    renewed_ratios = [math.exp(float(r[6])) for r in db["hist_renewals"] if int(r[5]) == 1]
    quick_ndr_naive = round(float(np.mean(renewed_ratios)), 4)

    effort = {
        "task": "task40",
        "rubric": "v6",
        "profile": "pairs",
        "steps": {
            "Step1": {"title": "Reconciled 31 Dec 2026 Opening Base ARR (B0)", "hard": True, "share": 25.0},
            "Step2": {"title": "FY2027 Contractually Recognized Additions (N_contracted)", "hard": True, "share": 25.0},
            "Step3": {"title": "FY2027 Installed-Base Cumulative NDR Path (R_net)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Reconciled Dec-2026 Opening Base ARR B0 and Enterprise ARR",
                "step": "Step1",
                "graded_as": "Step 1 result",
                "figure": "R1_opening_arr",
                "depends": [],
                "golden": figures["R1_opening_arr"],
                "bands": {"total": b1_t, "enterprise": b1_e},
                "passes": {
                    "quick": {"total": round(s1_core["routes"]["reflex"]["B0"], 4), "enterprise": round(s1_core["routes"]["reflex"]["B0_ent"], 4)},
                    "careful": {"total": round(s1_core["routes"]["rigorous"]["B0"], 4), "enterprise": round(s1_core["routes"]["rigorous"]["B0_ent"], 4)},
                    "thorough": figures["R1_opening_arr"],
                },
                "precedent": ["L16"],
            },
            {
                "id": "R2",
                "name": "Double-counted parent-child shadow-shell ARR stripped",
                "step": "Step1",
                "graded_as": "Step 1 result",
                "figure": "R2_overlap_stripped",
                "depends": [],
                "golden": figures["R2_overlap_stripped"],
                "band": b1_o,
                "passes": {
                    "quick": round(s1_core["routes"]["reflex"]["overlap"], 4),
                    "careful": round(s1_core["routes"]["rigorous"]["overlap"], 4),
                    "thorough": figures["R2_overlap_stripped"],
                },
                "precedent": ["L58"],
            },
            {
                "id": "R3",
                "name": "Cumulative FY2027 Q1-Q2 recognized contracted additions",
                "step": "Step2",
                "graded_as": "Step 2 result",
                "figure": "R3_additions_h1",
                "depends": [],
                "golden": figures["R3_additions_h1"],
                "bands": {"2027-Q1": b2["2027-Q1"], "2027-Q2": b2["2027-Q2"]},
                "passes": {
                    "quick": {"2027-Q1": round(cut["step2"]["N_reflex"]["2027-Q1"], 4), "2027-Q2": round(cut["step2"]["N_reflex"]["2027-Q2"], 4)},
                    "careful": {"2027-Q1": round(cut["step2"]["N_rigorous"]["2027-Q1"], 4), "2027-Q2": round(cut["step2"]["N_rigorous"]["2027-Q2"], 4)},
                    "thorough": figures["R3_additions_h1"],
                },
                "precedent": ["L32", "L49"],
            },
            {
                "id": "R4",
                "name": "Cumulative FY2027 Q3-Q4 recognized contracted additions",
                "step": "Step2",
                "graded_as": "Step 2 result",
                "figure": "R4_additions_h2",
                "depends": [],
                "golden": figures["R4_additions_h2"],
                "bands": {"2027-Q3": b2["2027-Q3"], "2027-Q4": b2["2027-Q4"]},
                "passes": {
                    "quick": {"2027-Q3": round(cut["step2"]["N_reflex"]["2027-Q3"], 4), "2027-Q4": round(cut["step2"]["N_reflex"]["2027-Q4"], 4)},
                    "careful": {"2027-Q3": round(cut["step2"]["N_rigorous"]["2027-Q3"], 4), "2027-Q4": round(cut["step2"]["N_rigorous"]["2027-Q4"], 4)},
                    "thorough": figures["R4_additions_h2"],
                },
                "precedent": ["L17", "L39"],
            },
            {
                "id": "R5",
                "name": "FY2027 Q1-Q2 cumulative installed-base NDR ratio",
                "step": "Step3",
                "graded_as": "Step 3 result",
                "figure": "R5_ndr_h1",
                "depends": [],
                "golden": figures["R5_ndr_h1"],
                "bands": {"2027-Q1": b3["2027-Q1"], "2027-Q2": b3["2027-Q2"]},
                "passes": {
                    "quick": {"2027-Q1": quick_ndr_naive, "2027-Q2": quick_ndr_naive},
                    "careful": {"2027-Q1": round(cut["step3"]["R_rigorous"]["2027-Q1"], 4), "2027-Q2": round(cut["step3"]["R_rigorous"]["2027-Q2"], 4)},
                    "thorough": figures["R5_ndr_h1"],
                },
                "precedent": ["L28", "L37"],
            },
            {
                "id": "R6",
                "name": "FY2027 Q3-Q4 cumulative installed-base NDR ratio",
                "step": "Step3",
                "graded_as": "Step 3 result",
                "figure": "R6_ndr_h2",
                "depends": [],
                "golden": figures["R6_ndr_h2"],
                "bands": {"2027-Q3": b3["2027-Q3"], "2027-Q4": b3["2027-Q4"]},
                "passes": {
                    "quick": {"2027-Q3": quick_ndr_naive, "2027-Q4": quick_ndr_naive},
                    "careful": {"2027-Q3": round(cut["step3"]["R_rigorous"]["2027-Q3"], 4), "2027-Q4": round(cut["step3"]["R_rigorous"]["2027-Q4"], 4)},
                    "thorough": figures["R6_ndr_h2"],
                },
                "precedent": ["L38", "L46"],
            },
            {
                "id": "R7",
                "name": "First FY2027 quarter crossing GBP 42.00M covenant milestone",
                "graded_as": "Recommendation",
                "figure": "R7_call",
                "depends": ["R1", "R3", "R4", "R5", "R6"],
                "golden": "2027-Q3",
                "passes": {
                    "quick": "2027-Q1",
                    "careful": "2027-Q1",
                    "thorough": "2027-Q3",
                },
                "precedent": ["L26", "L27"],
            },
        ],
        "hints": [
            {"sentence": "Unlinked post-migration subsidiary billing shells are double-counted inside consolidated parent MSA seat pools while Q4 credit memos mix overlap reversals with one-time P1 SLA outage credits", "rescues": ["R1", "R2"]},
            {"sentence": "Recognized FY2027 contracted additions must exclude bundled implementation fees and unwaived break-clause ramps, shift scheduled starts by architecture provisioning lag, and compute annual API ratchets on sustained 3-month minimums net of burst waivers", "rescues": ["R3", "R4"]},
            {"sentence": "Maturing 24-month and 36-month contracts hit unscreened first renewal walls governed by separate platform-embedded cure incidence and accelerating discretionary disengagement latency with posterior-weighted expansion", "rescues": ["R5", "R6"]},
        ],
        "routes": [
            {"name": "the golden", "answer": "2027-Q3", "golden": True},
            {"name": "reflex raw billing + unslipped CRM + trailing 12m NDR", "answer": "2027-Q1"},
            {"name": "rigorous partial crosswalk + flat lag + tenure logit", "answer": "2027-Q1"},
            {"name": "calibrated 12m Gate-1 survival extrapolation", "answer": "2027-Q2"},
            {"name": "generous over-stripped subsidiaries + no cure", "answer": "No FY2027 Trigger"},
            {"name": "cutoff missing-SSO & utilization-drop screen", "answer": "No FY2027 Trigger"},
        ],
        "factorial": {
            "profile": "pairs",
            "golden_answer": "2027-Q3",
            "reflex_route": {"answer": "2027-Q1"},
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": "2027-Q1"},
                {"steps": ["Step1", "Step3"], "answer": "2027-Q2"},
                {"steps": ["Step2", "Step3"], "answer": "2027-Q2"},
            ],
            "judgments": [
                {
                    "id": "S1", "step": "Step1", "kind": "stump",
                    "name": "Parent-subsidiary seat-pool & bank-wire ARR closure",
                    "precedent": ["L16", "L58"],
                    "dropped": {"answer": "2027-Q3", "results_moved": ["R1", "R2"]},
                    "alone": {"answer": "2027-Q2", "results_rescued": ["R1", "R2"]},
                },
                {
                    "id": "S2", "step": "Step2", "kind": "stump",
                    "name": "Contractual PS/break-clause/provisioning-lag & API ratchet replay",
                    "precedent": ["L32", "L46"],
                    "dropped": {"answer": "2027-Q3", "results_moved": ["R3", "R4"]},
                    "alone": {"answer": "2027-Q2", "results_rescued": ["R3", "R4"]},
                },
                {
                    "id": "S3", "step": "Step3", "kind": "stump",
                    "name": "Unpartitioned 6-feature Mixture-Cure renewal-gate & expansion MLE",
                    "precedent": ["L28", "L38"],
                    "dropped": {"answer": "2027-Q3", "results_moved": ["R5", "R6"]},
                    "alone": {"answer": "2027-Q1", "results_rescued": ["R5", "R6"]},
                },
            ],
        },
        "forcing": {
            "kind": "categorical",
            "golden_answer": "2027-Q3",
            "golden_family": [
                {"name": "Unpartitioned 6-feature Weibull+Logit Mixture-Cure MLE (golden)", "answer": "2027-Q3"},
                {"name": "Unpartitioned 6-feature L2-penalized Mixture-Cure + 365.25d proration", "answer": "2027-Q3"},
                {"name": "Unpartitioned 6-feature Log-logistic latency Mixture-Cure + 91.25d quarters", "answer": "2027-Q3"},
                {"name": "Unpartitioned 6-feature Log-normal latency Mixture-Cure + 360d proration", "answer": "2027-Q3"},
                {"name": "Unpartitioned 6-feature Probit/Cloglog cure + 2025-2026 lag window", "answer": "2027-Q3"},
                {"name": "Domain-partitioned 3+3 Weibull+Logit Mixture-Cure MLE", "answer": "2027-Q3"},
            ],
            "shortcuts": [
                {"name": "reflex raw billing + unslipped CRM + trailing 12m NDR", "answer": "2027-Q1"},
                {"name": "rigorous partial crosswalk + flat lag + tenure logit", "answer": "2027-Q1"},
                {"name": "calibrated 12m Gate-1 survival extrapolation", "answer": "2027-Q2"},
                {"name": "generous over-stripped subsidiaries + no cure", "answer": "No FY2027 Trigger"},
                {"name": "cutoff missing-SSO & utilization-drop screen", "answer": "No FY2027 Trigger"},
            ],
            "perturbations": [
                {"input": "proration_day_count_360_to_365_25", "answer": "2027-Q3"},
                {"input": "ar_timing_haircut_0_to_5pct", "answer": "2027-Q3"},
                {"input": "provisioning_lag_ols_vs_l1_vs_trimmed", "answer": "2027-Q3"},
                {"input": "mixture_cure_cluster_bootstrap_p05_p95", "answer": "2027-Q3"},
            ],
        },
        "pair_estimate": 16.2,
    }
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)

    # Build golden deliverables strictly from figures.json
    _build_golden_xlsx(os.path.join(GOLDEN_DIR, "alderbrook_fy2027_arr_model.xlsx"), figures)
    _build_golden_docx(os.path.join(GOLDEN_DIR, "alderbrook_fy2027_arr_forecast_memo.docx"), figures)

    # Stamp authentic distinct UK mtimes on every shipped file (strictly <= 2026-12-31)
    target_times = {
        "billing_v2_migration_engineering_notice.txt": dt.datetime(2026, 10, 16, 15, 22, 10, tzinfo=LONDON_TZ),
        "series_c_covenant_and_arr_memo.pdf": dt.datetime(2026, 11, 19, 16, 42, 8, tzinfo=LONDON_TZ),
        "enterprise_order_form_terms_extract.pdf": dt.datetime(2026, 12, 2, 14, 18, 44, tzinfo=LONDON_TZ),
        "billing_migration_map.csv": dt.datetime(2026, 12, 11, 9, 44, 12, tzinfo=LONDON_TZ),
        "cluster_outage_incident_log_2026.json": dt.datetime(2026, 12, 14, 11, 18, 36, tzinfo=LONDON_TZ),
        "implementation_provisioning_log_2024_2026.csv": dt.datetime(2026, 12, 16, 17, 5, 24, tzinfo=LONDON_TZ),
        "crm_account_hierarchy_2026.csv": dt.datetime(2026, 12, 18, 10, 32, 48, tzinfo=LONDON_TZ),
        "crm_order_forms_2024_2027.csv": dt.datetime(2026, 12, 19, 14, 12, 6, tzinfo=LONDON_TZ),
        "signed_enterprise_amendments.jsonl": dt.datetime(2026, 12, 20, 16, 28, 52, tzinfo=LONDON_TZ),
        "subscription_renewals_2024_2026.csv": dt.datetime(2026, 12, 21, 12, 41, 18, tzinfo=LONDON_TZ),
        "workspace_usage_snapshots_2024_2026.tsv": dt.datetime(2026, 12, 22, 18, 9, 34, tzinfo=LONDON_TZ),
        "relayops_webinar_pipeline_2026.csv": dt.datetime(2026, 12, 23, 11, 52, 40, tzinfo=LONDON_TZ),
        "engineering_sprint_velocity_2026.csv": dt.datetime(2026, 12, 24, 13, 17, 22, tzinfo=LONDON_TZ),
        "revops_q4_2026_closeout_notes.eml": dt.datetime(2026, 12, 28, 16, 42, 18, tzinfo=LONDON_TZ),
        "billing_ledger_2024_2026.csv": dt.datetime(2026, 12, 29, 19, 14, 56, tzinfo=LONDON_TZ),
        "bank_ar_settlements_2026.csv": dt.datetime(2026, 12, 30, 17, 48, 12, tzinfo=LONDON_TZ),
        "api_daily_burst_log_2026.csv": dt.datetime(2026, 12, 31, 14, 26, 44, tzinfo=LONDON_TZ),
    }
    postprocess.own_mtimes(TARGET_DIR, target_times)
    postprocess.zip_folder(TARGET_DIR, os.path.join(TASK_DIR, "target.zip"), prefix="")

    golden_times = {
        "alderbrook_fy2027_arr_model.xlsx": dt.datetime(2027, 1, 6, 14, 38, 0, tzinfo=LONDON_TZ),
        "alderbrook_fy2027_arr_forecast_memo.docx": dt.datetime(2027, 1, 6, 16, 12, 0, tzinfo=LONDON_TZ),
    }
    postprocess.own_mtimes(GOLDEN_DIR, golden_times)
    postprocess.zip_folder(GOLDEN_DIR, os.path.join(TASK_DIR, "golden.zip"), prefix="")

    # Emit metadata.json (zero answer numbers in decision!)
    files_list = sorted(os.listdir(TARGET_DIR))
    metadata = {
        "task": "task40",
        "architecture": 2,
        "domain": "product-analytics",
        "subdomain": "retention-cohort-lifetime-value-modeling",
        "objective": "forecasting",
        "organisation": ORG_NAME,
        "as_of_date": "2026-12-31",
        "pull_date": "2026-12-31",
        "currency": "GBP",
        "decision": "Identify the first FY2027 calendar quarter in which Recognized Contracted Net ARR across the RelayOps subscription book reaches or exceeds the Series C Tranche B covenant milestone.",
        "source": "process_mirror: unified coupled UK B2B enterprise SaaS production database generated deterministically by task40/generator/core.py and task40/generator/build.py",
        "license": "Synthetic operational process mirror (Alderbrook Systems Ltd, author-generated for Sulfur evaluation)",
        "files": [
            {
                "name": fn,
                "source": "Alderbrook Systems Ltd operational mirror (task40/generator/build.py)",
                "pull_date": target_times[fn].strftime("%Y-%m-%d"),
                "license": "Synthetic operational mirror",
            }
            for fn in files_list
        ],
        "distractors": [
            "relayops_webinar_pipeline_2026.csv",
            "engineering_sprint_velocity_2026.csv",
        ],
        "deliverables": [
            "alderbrook_fy2027_arr_forecast_memo.docx",
            "alderbrook_fy2027_arr_model.xlsx",
        ],
    }
    with open(os.path.join(TASK_DIR, "metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(metadata, fh, indent=2)

    print(f"BUILT task40 v2 -> call={figures['call']} (ARR Q1..Q4 = {figures['combine']['ARR_gold']})")
    print(f"  Step 1: B0={figures['step1']['B0_total']:.4f}M, Ent={figures['step1']['B0_enterprise']:.4f}M, Strip={figures['step1']['overlap_stripped']:.4f}M, BankQ4={figures['step1']['bank_q4_m']:.4f}M")
    print(f"  Step 2: N_gold={figures['step2']['N_gold']}")
    print(f"  Step 3: R_gold={figures['step3']['R_gold']} (fals emp={figures['step3']['fals_emp']:.4f}, gold={figures['step3']['fals_gold']:.4f})")
    print(f"  Files cut: {len(files_list)} in target/, 2 in golden/")


if __name__ == "__main__":
    main()
