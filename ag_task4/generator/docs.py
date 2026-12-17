#!/usr/bin/env python3
"""Generate both RSMSA PDF documents for ag_task4 (architecture v4) via officepdf.build.

Strict anti-leak discipline:
  - States ONLY operational WHAT definitions, statutory threshold bands, plan codes,
    factual institutional rules, accounting rules, and baseline 2025 operational summaries.
  - Zero statistical estimator or bias terms (no IIA, mixed logit, random coefficient,
    Alonso, Roy, Athey-Haile, order statistic, competing risks, survival function,
    Heckman, upper envelope, cross-hauling, Flegg, Leontief Jacobian, MLE, GMM).
  - Zero verbatim snake_case column inventories (avoids leak.py sweep 12).
  - Zero em dashes or en dashes.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402
from sim import ORG_NAME, PERSONAS  # noqa: E402


def _styles():
    navy = colors.HexColor("#16324F")
    slate = colors.HexColor("#44546A")
    return dict(
        kicker=ParagraphStyle("Kicker", fontName="Helvetica-Oblique", fontSize=8.6, leading=11.5, textColor=slate, spaceAfter=2),
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.8, leading=17.2, textColor=navy, spaceAfter=4),
        meta=ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.6, leading=11.5, textColor=slate, spaceAfter=8),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.4, leading=13.2, textColor=navy, spaceBefore=8.0, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.0, leading=12.4, spaceAfter=4.0),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.8, leading=12.2, leftIndent=12, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.1, leading=10.6, textColor=slate, spaceBefore=6),
    )


def build_framework_pdf(out_dir):
    """Governing Charter RSMSA-DL-2026-01: defines statutory bands, plan codes, and WHAT definitions."""
    st = _styles()

    matrix_rows = [
        ["Plan Component", "Lower Tier (Band 0)", "Middle Tier (Band 1)", "Upper Tier (Band 2)"],
        [
            "Outer Corridor Phasing\n(2030 Core-to-Outer Gain)",
            "Under 35.0k/day:\nCore Rail Spine Only\n(Defer Outer Branch)",
            "35.0k to under 58.0k/day:\nCore Rail + Outer Express\nBRT Feeder",
            "58.0k/day and above:\nFull Dual-Branch\nHeavy Rail",
        ],
        [
            "Station-Precinct TOD Zoning\n(Dedicated Office Uplift)",
            "Under 190.0%:\nDeficit-Grant Required\nTOD Framework",
            "190.0% to under 260.0%:\nStandard Commercial-Anchor\nTOD Land-Value Capture",
            "260.0% and above:\nSelf-Financing High-Yield\nTOD District",
        ],
        [
            "National Co-Financing\n(Deltalijn Type-I GVA Mult.)",
            "Under 1.26 EUR/EUR:\nExtended 8-Year Phased\nCo-Financing (2027-2034)",
            "1.26 to under 1.59 EUR/EUR:\n6-Year Standard National\nCo-Financing (2027-2032)",
            "1.59 EUR/EUR and above:\nAccelerated 4-Year\nGrowth Bond (2027-2030)",
        ],
    ]
    matrix_tbl = Table(matrix_rows, colWidths=[122, 118, 124, 118])

    story = [
        Paragraph(ORG_NAME.upper(), st["kicker"]),
        Paragraph("2027-2032 Deltalijn Corridor Spatial Planning and Capital Authorization Charter", st["title"]),
        Paragraph(
            f"Document Ref: RSMSA-DL-2026-01  |  Approved: 19 December 2025  |  "
            f"Issued by: Spatial Economics and Capital Programming ({PERSONAS['director']}, Delft)",
            st["meta"],
        ),
        Paragraph("1. Authorization Scope, Cutoff Date, and Option Matrix", st["h1"]),
        Paragraph(
            "<b>1.1 Appraisal Basis and Valuation Cutoff:</b> All corridor demand forecasts, station-precinct land-value "
            "assessments, and regional economic multiplier calculations submitted to the Provincial Spatial Council of "
            "Zuid-Holland are anchored as of <b>31 December 2025</b> and denominated in <b>2025 constant EUR</b>. The baseline "
            "metropolitan capital programme allocates <b>EUR 1,450.0 million</b> (EUR 1.45 billion) of direct civil, rail-"
            "systems, freight-interface, and urban precinct expenditure across 2027 through 2032.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Integrated Plan Selection Rule:</b> The board authorizes one integrated corridor phasing, station-precinct "
            "zoning, and national co-financing plan determined by the ordered triple of statutory bands across three "
            "independent metropolitan benchmarks: (a) 2030 Core-to-Outer Polder Branch daily commuting gain, (b) dedicated "
            "Commercial-Office station-precinct percentage land-value uplift, and (c) Deltalijn Type-I regional gross value "
            "added (GVA) multiplier. Each statutory band applies strictly to its own benchmark with no cross-benchmark netting. "
            "Each statutory band is lower-inclusive and upper-exclusive: values equal to a tier boundary enter the upper tier.",
            st["body"],
        ),
        Spacer(1, 3),
        KeepTogether([matrix_tbl]),
        Spacer(1, 4),
        Paragraph(
            "<b>1.3 Official Plan Designations:</b> Three aligned flagship authorizations carry named charter codes: "
            "<b>Plan P1-Lite</b> for Band Profile (0, 0, 0) (Core Rail Spine Only, Deficit-Grant Required TOD, Extended 8-Year "
            "Co-Financing); <b>Plan P2-Standard</b> for Band Profile (1, 1, 1) (Core Rail + Outer Express BRT Feeder, Standard "
            "Commercial-Anchor TOD Land-Value Capture, 6-Year Standard National Co-Financing 2027-2032); and <b>Plan P3-Full</b> "
            "for Band Profile (2, 2, 2) (Full Dual-Branch Heavy Rail, Self-Financing High-Yield TOD District, Accelerated 4-Year "
            "Growth Bond). Any mixed off-diagonal combination carries the hybrid charter code Plan P(ModeBand+1)-(LVCBand)-(FinBand) "
            "matching its three component mandates.",
            st["body"],
        ),
        Paragraph(
            "<b>1.4 Scope Exclusions:</b> Provincial recreational bicycle path counter logs and municipal listed-monument "
            "conservation grant registers sit under separate provincial leisure and cultural heritage votes and are excluded "
            "from Deltalijn capital appraisal calculations.",
            st["body"],
        ),
        Paragraph("2. Operational Definitions for Metropolitan Commuting Forecasts", st["h1"]),
        Paragraph(
            "<b>2.1 2030 Outer Polder Branch Daily Commuting Gain (thousands/day):</b> Defined strictly as the projected net "
            "incremental change (2030 proposed rapid-rail timetable minus 2025 baseline) in daily weekday commuters travelling "
            "from the <b>22 Rotterdam-Delft-Haaglanden core employment hubs</b> to the <b>6 Outer Polder Branch residential "
            "wards</b>, evaluated using <b>peak door-to-door rail and transit-equivalent travel times</b> (excluding off-peak "
            "highway road times). For 2030 corridor evaluation, total weekday employment at each of the 48 metropolitan "
            "employment hubs is held fixed at its registered 2025 commuter count while residential ward totals respond freely "
            "to the improved timetable (neither creating new metropolitan jobs nor freezing 2025 ward housing totals).",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 2030 Core-to-Suburban Ring Daily Commuting Relief (thousands/day):</b> Defined strictly as the projected "
            "net daily reduction (2025 baseline minus 2030 proposed rapid-rail timetable) in weekday peak commuters travelling "
            "from the <b>22 Rotterdam-Delft-Haaglanden core employment hubs</b> to the <b>13 intermediate Suburban Ring "
            "residential wards</b>, expressed in thousands of commuters per weekday.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Historical Timetable Acceleration Validation:</b> Where multiple origin-constrained commuting models fit "
            "the 2025 commuting matrix, the RSMSA mobility team selects the forecast specification that most accurately "
            "reproduces the observed pair-level commuting shifts recorded in the metropolitan mobility archive across the "
            "completed 2022-2025 regional timetable acceleration.",
            st["bul"],
        ),
        Paragraph("3. Operational Definitions for Station-Precinct Land-Value Appraisal", st["h1"]),
        Paragraph(
            "<b>3.1 Dedicated Commercial-Office TOD Percentage Land-Value Uplift (%):</b> The station-precinct zoning "
            "ordinance establishes <b>exclusionary single-use Commercial-Office parcels</b> adjacent to new rapid-rail "
            "platforms. Appraisal requires the unconditional percentage increase in expected Commercial-Office land value "
            "per square meter when a parcel moves from its pre-rail accessibility baseline to its post-rail TOD target "
            "accessibility as scheduled in the station-precinct zoning specification: 100 times (expected post-rail value "
            "divided by expected pre-rail value minus 1), expressed in percent.",
            st["bul"],
        ),
        Paragraph(
            "<b>3.2 Dedicated Residential Station-Hub Land Value (EUR per square meter):</b> Under exclusionary single-use "
            "Residential TOD zoning at the designated station-hub accessibility level and reference parcel lot-frontage "
            "and park-school profile, fiscal land-value capture calculations require the <b>arithmetic expected equilibrium "
            "land value in EUR per square meter</b> (not the geometric median) for a dedicated Residential parcel.",
            st["bul"],
        ),
        Paragraph(
            "<b>3.3 Municipal Land-Auction Format and Cadastral Metric Standardization:</b> Municipal land offices across "
            "Zuid-Holland allocate unrestricted mixed-use parcels through <b>open ascending public auctions (openbare "
            "veiling bij opbod)</b> among Commercial Office, Logistics, and Residential developers, where bidding advances "
            "until the final competing bidder withdraws and the parcel closes to the highest-bidding sector at the "
            "withdrawal price of that last competing bid. All historical auction records must be converted to standardized "
            "metric EUR per square meter prior to estimation: legacy pre-2021 notary extracts reported in Dutch ares use "
            "semicolon delimiters and European comma decimal marks and convert at <b>100 square meters per are</b> "
            "(reported EUR per are divided by 100).",
            st["bul"],
        ),
        Paragraph("4. Operational Definitions for Regional Input-Output Appraisal", st["h1"]),
        Paragraph(
            "<b>4.1 Deltalijn Type-I Regional GVA Multiplier (EUR/EUR):</b> Defined on the eight Eurostat NACE capital "
            "and urban industry groups using the national technical coefficients, industry value-added shares, and the "
            "EUR 1.45 billion Deltalijn direct demand weights as total direct-plus-indirect metropolitan Gross Value Added "
            "generated per euro of direct programme Gross Value Added: (value-added vector transposed times regional "
            "total-requirements inverse times programme demand vector) divided by (value-added vector transposed times programme "
            "demand vector). Household-induced (Type-II) rounds are excluded.",
            st["bul"],
        ),
        Paragraph(
            "<b>4.2 Programme-Weighted Local Supply Retention (%):</b> Defined as 100 times the direct-demand-weighted "
            "average of sector-specific metropolitan regional purchase coefficients across the eight NACE sectors, "
            "weighted strictly by the Deltalijn direct capital demand shares. For RSMSA appraisal purposes, regional "
            "purchase coefficients represent <b>observed metropolitan supply retention measured empirically from the CBS "
            "Zuid-Holland sub-regional quarterly sectoral output panel</b>, rather than non-survey coefficients imputed "
            "from regional employment shares or location quotients.",
            st["bul"],
        ),
        Paragraph(
            "<b>4.3 Regional Accounts Release Vintage Convention:</b> Quarterly sub-regional sectoral output series follow "
            "Statistics Netherlands (CBS) publication governance across the 50 closed quarters from 2013Q2 through 2025Q3. "
            "Analytical work must retain strictly the latest <b>definitive</b> release vintage for every sub-region, quarter, "
            "and industry group, excluding superseded provisional estimates.",
            st["bul"],
        ),
        Paragraph("5. Required Capital Docket Deliverables", st["h1"]),
        Paragraph(
            "Submissions to the Provincial Spatial Council must provide: (1) a linked spatial appraisal Excel workbook "
            "carrying the executive phasing authorization, commuting forecast schedules, station land-value schedules, "
            "regional input-output schedules, and 2027-2032 capital trajectory; (2) a machine-readable CSV phasing "
            "schedule aligned with the workbook; and (3) a concise board slide deck opening on the authorized plan and "
            "summarizing the spatial tradeoffs for the budget review.",
            st["body"],
        ),
        Paragraph(
            f"Approved by {PERSONAS['director']} (Director of Spatial Programming) and {PERSONAS['council_clerk']} "
            f"(Secretary, Provincial Spatial Council), {ORG_NAME}, Poortweg 18, 2612 PA Delft, 19 December 2025.",
            st["small"],
        ),
    ]

    utc = dt.timezone.utc
    officepdf.build(
        os.path.join(out_dir, "rsmsa_deltalijn_spatial_planning_framework.pdf"),
        story,
        title="2027-2032 Deltalijn Corridor Spatial Planning and Capital Authorization Charter",
        author=PERSONAS["director"],
        subject="RSMSA Deltalijn Corridor Authorization Governance Charter",
        header=f"{ORG_NAME}  |  RSMSA-DL-2026-01",
        footer="Spatial Planning and Capital Authorization Charter (As of 31 December 2025)",
        created=dt.datetime(2025, 12, 19, 14, 42, 0, tzinfo=utc),
        modified=dt.datetime(2025, 12, 19, 15, 18, 0, tzinfo=utc),
        producer="LibreOffice 24.2",
    )


def build_capacity_report_pdf(out_dir, world):
    """Context report RSMSA-NET-2025-14: baseline 2025 operational inventory only (zero golden figures)."""
    st = _styles()
    s1 = world["s1"]
    s2 = world["s2"]
    s3 = world["s3"]

    tot_comm = int(s1["W_hub"].sum())
    core_comm = int(s1["W_hub"][:22].sum())
    base_outer = int(s1["T_obs"][:22, 24:].sum())
    core_share = 100.0 * core_comm / tot_comm
    avg_core_outer_2025 = float(s1["tau"][:22, 24:].mean())
    avg_core_outer_2030 = float(s1["tau_2030"][:22, 24:].mean())
    upg_mask = s1["upgraded_2022_2025"] == 1
    n_upg_pairs = int(upg_mask.sum())
    hist_obs_gain = int((s1["T_obs"][upg_mask] - s1["T_obs_2022"][upg_mask]).sum())

    n_off = int((s2["win"] == 0).sum())
    n_log = int((s2["win"] == 1).sum())
    n_res = int((s2["win"] == 2).sum())
    tot_parcels = int(s2["N"])
    tot_ha = float(s2["parcel_area_sqm"].sum() / 10000.0)

    inv_rows = [
        ["Metropolitan Baseline Dimension (As of 31 Dec 2025)", "Observed 2025 Count / Scale", "Coverage Notes"],
        ["Tracked Employment Hubs / Residential Wards", f"{s1['M']} hubs / {s1['J']} wards", "Rotterdam, Delft, Den Haag, Westland, Drechtsteden"],
        ["Weekday Peak Commuters in Network Registry", f"{tot_comm:,} commuters/day", f"Core RDH hubs represent {core_share:.1f}% ({core_comm:,}/day)"],
        ["Current Core-to-Outer Polder Daily Commuters", f"{base_outer:,} commuters/day", f"Mean peak travel time {avg_core_outer_2025:.1f} min -> {avg_core_outer_2030:.1f} min"],
        ["Completed 2022-2025 Timetable Acceleration Archive", f"{n_upg_pairs} upgraded OD pairs", f"Observed net shift +{hist_obs_gain:,} commuters/day (inner + outer-suburban)"],
        ["Mixed-Use Parcel Sales across Zuid-Holland (2020-2025)", f"{tot_parcels:,} auctions", f"Total transacted land area {tot_ha:,.1f} hectares"],
        ["Observed Winning-Sector Mix (Office / Log / Res)", f"{n_off:,} / {n_log:,} / {n_res:,}", "Unrestricted mixed-use municipal auctions"],
        ["Regional Employment Scale in Zuid-Holland (2025)", f"{s3['total_zh_fte']:,.1f}k FTE", f"{100.0 * s3['e_share']:.1f}% of {s3['total_nl_fte']:,.1f}k national FTE"],
    ]
    inv_tbl = Table(inv_rows, colWidths=[185, 130, 167])

    story = [
        Paragraph(ORG_NAME.upper(), st["kicker"]),
        Paragraph("Deltalijn Baseline Network Capacity and Land-Inventory Brief (2025)", st["title"]),
        Paragraph(
            f"Document Ref: RSMSA-NET-2025-14  |  Issued: 30 December 2025  |  "
            f"Prepared by: Corridor Engineering and Mobility Intelligence ({PERSONAS['mobility_lead']} and {PERSONAS['engineer']}, Rotterdam)",
            st["meta"],
        ),
        Paragraph("1. Polycentric Corridor Geography and Outer Polder Bottleneck", st["h1"]),
        Paragraph(
            f"The Rijn-Schie metropolitan commuting shed links {s1['M']} major employment concentrations across the "
            f"Rotterdam-Delft-Haaglanden urban core, Westland-Leiden, and Drechtsteden corridors with {s1['J']} "
            f"residential wards, representing {tot_comm:,} daily weekday peak commuters in 2025. Six clustered growth "
            f"wards along the Outer Polder Branch (Pijnacker, Berkel, Bleiswijk, Bergschenhoek, Zevenhuizen, and "
            f"Moerkapelle) currently rely on congested regional feeder roads and transfer links, averaging "
            f"{avg_core_outer_2025:.1f} minutes door-to-door from core employment hubs and carrying {base_outer:,} "
            f"core-hub commuters per weekday. Under the proposed 2030 Deltalijn rapid-rail engineering timetable, "
            f"peak door-to-door rail travel times from core hubs to the six Outer Polder wards fall to an average of "
            f"{avg_core_outer_2030:.1f} minutes.",
            st["body"],
        ),
        Spacer(1, 3),
        KeepTogether([inv_tbl]),
        Spacer(1, 5),
        Paragraph("2. Station-Precinct Land Assembly and Municipal Cadastral History", st["h1"]),
        Paragraph(
            f"Between January 2020 and December 2025, municipal land offices and private notaries across Zuid-Holland "
            f"recorded {tot_parcels:,} unrestricted mixed-use land auction closings totaling {tot_ha:,.1f} hectares "
            f"across commercial office ({n_off:,} closings), industrial logistics ({n_log:,} closings), and residential "
            f"({n_res:,} closings) development uses. Municipal land offices dispose of unrestricted lots through open "
            f"ascending public auctions (openbare veiling bij opbod), with competing Commercial Office, Logistics, and "
            f"Residential developers bidding upward until the final competing bidder withdraws and the parcel closes to "
            f"the highest-bidding sector at the withdrawal price of that last competing bid. Auctions spanned eighteen "
            f"urban and suburban cadastral districts ranging from Rotterdam-Centrum and Delft-Schieoevers to "
            f"Lansingerland-Berkel and Zuidplas-Nieuwerkerk ahead of the corridor station-precinct zoning ordinance.",
            st["body"],
        ),
        Paragraph("3. Provincial Industrial Supply Base and Sub-Regional Coverage", st["h1"]),
        Paragraph(
            f"Zuid-Holland accounts for {s3['total_zh_fte']:,.1f} thousand FTE ({100.0 * s3['e_share']:.1f}% of the "
            f"{s3['total_nl_fte']:,.1f} thousand national FTE workforce), anchored by maritime port logistics, rail "
            f"and heavy civil engineering, precision machinery, and specialized business services across six COROP "
            f"statistical regions (48 economic sub-regions). Closed quarterly sub-regional sectoral output series "
            f"compiled by Statistics Netherlands (CBS) span 50 quarters from 2013Q2 through 2025Q3 across the eight "
            f"tracked Eurostat NACE industry groups.",
            st["body"],
        ),
        Paragraph(
            f"Compiled by {PERSONAS['mobility_lead']} (Mobility Intelligence), "
            f"{PERSONAS['land_lead']} (Cadastral Markets), and {PERSONAS['io_lead']} (Regional Accounts), "
            f"Rotterdam, 30 December 2025.",
            st["small"],
        ),
    ]

    utc = dt.timezone.utc
    officepdf.build(
        os.path.join(out_dir, "rsmsa_corridor_capacity_report.pdf"),
        story,
        title="Deltalijn Baseline Network Capacity and Land-Inventory Brief (2025)",
        author=PERSONAS["mobility_lead"],
        subject="RSMSA 2025 Baseline Network and Land Inventory Summary",
        header=f"{ORG_NAME}  |  RSMSA-NET-2025-14",
        footer="Baseline Network Capacity Brief (30 December 2025)",
        created=dt.datetime(2025, 12, 30, 15, 22, 0, tzinfo=utc),
        modified=dt.datetime(2025, 12, 30, 16, 27, 0, tzinfo=utc),
        producer="LibreOffice 24.2",
    )
