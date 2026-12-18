#!/usr/bin/env python3
"""ag_task13/generator/pack.py -- Build WBMPA's 20 operational input files in target/ and target.zip.

Imports generate_wbmpa_utility_database directly from core.py so every shipped file comes from the same
coupled 19-month single-agency Indiana municipal electric utility engine with zero figure drift.
"""
import csv
import datetime as dt
import json
import math
import os
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

import core
import officepdf
import postprocess

ORG = "Wabash Basin Municipal Power Agency"
INDY_TZ = ZoneInfo("America/Indiana/Indianapolis")
EST_TZ = dt.timezone(dt.timedelta(hours=-5))
BASE_DATE = dt.date(2026, 7, 1)  # Day 0 in core.py
H2_START_DATE = dt.date(2027, 7, 1)  # Day 365 in core.py

DISTRACTOR_FILES = [
    "wbmpa_pole_attachment_joint_use_2027.tsv",
    "miso_zone6_ancillary_regulation_clearing_2027.json",
    "wbmpa_substation_oil_dga_lab_tests_2027.xlsx",
]

BRANCH_IDS = [
    "BR-01", "BR-02", "BR-03", "BR-04", "BR-05",
    "BR-06", "BR-07", "BR-08", "BR-09",
]

BUS_COUNTIES = [
    "Tippecanoe", "Tippecanoe", "Carroll", "Clinton",
    "Tippecanoe", "Clinton", "White",
]

BRANCH_RATINGS_MVA = [380.0, 380.0, 220.0, 220.0, 220.0, 180.0, 160.0, 160.0, 160.0]


def _cache_xlsx_values(xlsx_path, sheet_caches):
    """Populate exact cached <v> values on formula cells inside an openpyxl .xlsx before normalize_ooxml.

    sheet_caches: dict mapping 1-based sheet index (int) -> dict of {cell_ref: value (float|int|str)}.
    """
    import zipfile
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ET.register_namespace("", ns)
    tmp_path = xlsx_path + ".cachetmp"
    with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            matched_idx = None
            for s_idx in sheet_caches:
                if item.filename == "xl/worksheets/sheet%d.xml" % s_idx:
                    matched_idx = s_idx
                    break
            if matched_idx is not None:
                root = ET.fromstring(data)
                cmap = sheet_caches[matched_idx]
                for c_el in root.iter("{%s}c" % ns):
                    ref = c_el.attrib.get("r")
                    if ref in cmap:
                        val = cmap[ref]
                        v_el = c_el.find("{%s}v" % ns)
                        if v_el is None:
                            v_el = ET.SubElement(c_el, "{%s}v" % ns)
                        if isinstance(val, str):
                            c_el.attrib["t"] = "str"
                            v_el.text = val
                        else:
                            c_el.attrib.pop("t", None)
                            v_el.text = repr(float(val)) if isinstance(val, float) else str(val)
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            zout.writestr(item, data)
    os.replace(tmp_path, xlsx_path)


def _est_dt(abs_hour_idx):
    """Fixed EST (UTC-5) datetime for 0-indexed hour from 2026-07-01 00:00 EST."""
    base = dt.datetime(2026, 7, 1, 0, 0, 0, tzinfo=EST_TZ)
    return base + dt.timedelta(hours=int(abs_hour_idx))


def _local_iso(abs_hour_idx):
    """Wall-clock Eastern ISO-8601 string with explicit -04:00 (EDT) or -05:00 (EST) offset."""
    return _est_dt(abs_hour_idx).astimezone(INDY_TZ).isoformat()


def _day_date(day_idx):
    return BASE_DATE + dt.timedelta(days=int(day_idx))


def _non_step_ids(rng, prefix, count, start=1017, step_lo=2, step_hi=17):
    """Generate realistic non-constant-step entity identifiers, shuffled so ordering carries no stride."""
    vals = []
    cur = start
    for _ in range(count):
        cur += int(rng.integers(step_lo, step_hi + 1))
        vals.append(cur)
    rng.shuffle(vals)
    return ["%s-%05d" % (prefix, v) for v in vals]


def _style_wb_sheet(ws, col_widths, num_fmts=None, freeze="A2"):
    """Apply clean utility styling to an openpyxl worksheet."""
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(bottom=thin)

    ws.freeze_panes = freeze
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 22

    for r_idx in range(2, ws.max_row + 1):
        for c_idx in range(1, ws.max_column + 1):
            c = ws.cell(r_idx, c_idx)
            c.font = body_font
            c.border = border
            if num_fmts and c_idx in num_fmts:
                c.number_format = num_fmts[c_idx]
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif isinstance(c.value, (int, float)):
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width


def _build_iurc_order_pdf(path):
    """Write iurc_cause_46182_filing_order.pdf via LibreOffice Writer (officepdf.py)."""
    h_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.5, spaceBefore=0, spaceAfter=4,
                             textColor=colors.HexColor("#102A43"))
    h_sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=9.2, spaceBefore=0, spaceAfter=10,
                           textColor=colors.HexColor("#486581"))
    h_sec = ParagraphStyle("Sec", fontName="Helvetica-Bold", fontSize=10.5, spaceBefore=10, spaceAfter=4,
                           textColor=colors.HexColor("#102A43"))
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.0, spaceBefore=0, spaceAfter=5,
                          textColor=colors.HexColor("#1F2933"))
    note = ParagraphStyle("Note", fontName="Helvetica-Oblique", fontSize=8.3, spaceBefore=2, spaceAfter=6,
                          textColor=colors.HexColor("#486581"))

    tbl_style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.3),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BCCCDC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ])

    story = [
        Paragraph("STATE OF INDIANA - INDIANA UTILITY REGULATORY COMMISSION", h_title),
        Paragraph(
            "Cause No. 46182 Final Order &amp; Semi-Annual Compliance Filing Directives | "
            "Petitioner: Wabash Basin Municipal Power Agency (WBMPA) | Issued: June 18, 2027",
            h_sub,
        ),
        Paragraph(
            "This Final Order establishes the binding accounting definitions, tariff transition rules, wholesale "
            "loss-allocation principles, and FY2028 rate-action triggers governing Wabash Basin Municipal Power "
            "Agency's semi-annual energy-balance and rate true-up compliance filing for the second half of calendar "
            "year 2027 (H2 2027). Any FY2028 tariff adjustment, re-pricing docket, or FERC Open-Access Transmission "
            "Tariff (OATT) filing effective July 1, 2028 shall rest exclusively upon the conformed H2 2027 figures "
            "certified under this Order.",
            body,
        ),
        Paragraph("1. Reporting Window, Territorial Scope, and Wholesale Control Basis", h_sec),
        Paragraph(
            "<b>1.1 Statutory Audit Window and Clock Basis.</b> The H2 2027 statutory reporting window runs from "
            "2027-07-01 00:00 through 2027-12-31 23:59 Eastern Standard Time (fixed EST, UTC-5, without daylight-"
            "saving adjustment), spanning exactly 184 calendar days and 4,416 operating hours. All wholesale energy "
            "statements, hourly substation telemetry, and retail service-date boundaries shall be conformed to fixed "
            "EST prior to aggregation.",
            body,
        ),
        Paragraph(
            "<b>1.2 Single Integrated Agency Territory.</b> Compliance reporting covers WBMPA's single integrated "
            "Central Indiana electric service territory spanning Tippecanoe, Carroll, and Clinton counties, comprising "
            "its five standard retail customer classes billed across 67 staggered territorial meter-reading routes, "
            "its behind-the-meter distributed energy resource (DER) portfolio metered on synchronized monthly AMR "
            "cycles, and its 7-bus, 9-branch 69 kV subtransmission loop interconnected to MISO Zone 6 at the "
            "Lafayette North 138/69 kV bulk station.",
            body,
        ),
        Paragraph(
            "<b>1.3 Wholesale Settlement Vintage.</b> Final MISO S105 settlement statements govern hourly bulk "
            "injections, net native wholesale supply (MWh), wholesale energy cost (USD), and metered third-party "
            "co-op wheeling volumes (MWh) across the 4,416 H2 2027 EST hours, superseding preliminary S7 and "
            "intermediate S55 revisions.",
            body,
        ),
        Paragraph("2. Component Accounting Standards", h_sec),
        Paragraph(
            "<b>2.1 Standard Retail Energy Attribution and Approved Tariff Schedule.</b> Standard retail energy sales "
            "(Calendarized_Retail_Sales_MWh) and standard retail energy revenue (Calendarized_Retail_Energy_Revenue_USD) "
            "must reflect actual physical electricity delivered to WBMPA's five standard retail billing classes during "
            "the H2 2027 calendar window (2027-07-01 through 2027-12-31 inclusive), rather than raw statement billing "
            "dates. Staggered multi-month billing routes straddling July 1 or December 31 must be attributed to "
            "actual H2 2027 calendar-period consumption. Standard retail revenue is evaluated by applying the "
            "approved FY2027-FY2028 retail energy tariff rates below to each rate class's reconciled H2 2027 "
            "calendar-period MWh. Behind-the-meter DER accounts are accounted for separately under Section 2.2.",
            body,
        ),
    ]

    rate_rows = [
        ["Standard Rate Class", "Tariff Code", "Approved Energy Rate ($/MWh)", "Standard Billing Cadence"],
        ["Res_ElecHeat", "RS-EH", "$124.50", "Bi-monthly (60-day staggered routes)"],
        ["Res_GasHeat", "RS-GH", "$128.00", "Bi-monthly (60-day staggered routes)"],
        ["Comm_General", "GS-COM", "$114.20", "45-day staggered routes"],
        ["Ind_ThreeShift", "IS-3S", "$82.60", "36-day staggered routes"],
        ["Muni_Ag_Water", "MA-WAT", "$96.40", "Bi-monthly (60-day staggered routes)"],
    ]
    t_rates = Table(rate_rows, colWidths=[115, 70, 125, 165])
    t_rates.setStyle(tbl_style)
    story.append(KeepTogether([t_rates, Spacer(1, 6)]))

    story.extend([
        Paragraph(
            "<b>2.2 Indiana SEA 309 Distributed Energy Resource (DER) Tariff Accounting.</b> WBMPA's behind-the-meter "
            "DER portfolio is governed by Indiana Senate Enrolled Act 309 and this Commission's tariff transition rules:",
            body,
        ),
        Paragraph(
            "(a) <i>Legacy Net Energy Metering (Legacy NEM) vs. Grandfathering Forfeiture.</i> Premises with an "
            "original interconnection date prior to 2022-07-01 retain grandfathered Legacy Monthly-Netting NEM status "
            "unless a disqualifying modification or transfer occurs. Grandfathering is permanently forfeited, transitioning "
            "the premise to Instantaneous Excess Distributed Generation (EDG) effective in the billing month of the "
            "event, upon any of the following: (i) nameplate AC inverter capacity expansion strictly exceeding 10.0% "
            "(&gt; 10.0%), (ii) commissioning of grid-exporting battery storage, or "
            "(iii) change in customer account holder / premise ownership transfer. Minor inverter repairs or "
            "replacements at or below 10.0% capacity expansion and non-exporting backup-only storage do not trigger "
            "forfeiture. Premises originally interconnected on or after 2022-07-01 take service under Instantaneous EDG.",
            body,
        ),
        Paragraph(
            "(b) <i>PURPA Qualifying Facility Exclusion.</i> Generators operating under dedicated-meter PURPA "
            "Qualifying Facility Buy-All/Sell-All Power Purchase Agreements sell gross output "
            "directly at wholesale and do not generate behind-the-meter retail export deductions; only their metered "
            "premise consumption enters agency net retail delivery.",
            body,
        ),
        Paragraph(
            "(c) <i>Instantaneous EDG Gross Export Credits and Non-Export Financial Riders.</i> Under Instantaneous "
            "EDG, WBMPA bills gross hourly energy imports and credits gross hourly energy exports at "
            "1.25 times the monthly average MISO Zone 6 Lafayette North CPNode Locational Marginal Price "
            "(1.25 x monthly CPNode LMP, $/MWh). Participating DER accounts may also hold separate non-export financial "
            "rider agreements covering Interruptible Demand-Response curtailment ($8.40/kW-month x contracted kW x "
            "monthly event-tier multiplier) and Reactive Power-Factor compliance bonuses; non-export financial rider "
            "credits do not reflect energy exported to the grid and are excluded from EDG export energy accounting "
            "and DER cost-shift calculations. Net grid energy delivered to an EDG premise equals gross metered imports "
            "minus gross EDG exports.",
            body,
        ),
        Paragraph(
            "(d) <i>Legacy NEM Credit-Bank Recognition and Total DER Tariff Settlement Liability.</i> Under Legacy "
            "NEM, surplus generation in a billing month deposits into the customer's kWh rollover bank and deficit "
            "consumption draws down banked kWh. Net credit-bank redemption (monthly bank redemptions minus monthly "
            "bank deposits) represents physical energy supplied during H2 2027 without current-period billing and "
            "is added to metered billed MWh to obtain Legacy NEM net grid delivery (DER_Net_Grid_Delivery_MWh). "
            "Total Cause 46182 DER Tariff Settlement Liability (DER_Tariff_Settlement_USD) equals total H2 2027 "
            "Instantaneous EDG export credit dollars plus Legacy NEM net credit-bank redemptions valued at each "
            "premise's retail energy tariff rate ($/MWh).",
            body,
        ),
        Paragraph(
            "<b>2.3 Subtransmission Losses, Certified 12.47 kV Distribution Losses, and FERC Order 888 Wheeling.</b> "
            "Technical distribution losses on WBMPA's 12.47 kV radial feeders are certified for FY2027-FY2028 at "
            "3.42% of Net Native Wholesale Supply (Certified_12kV_Loss_MWh = 0.0342 x Net_Native_Wholesale_Supply_MWh). "
            "Physical energy losses across WBMPA's 7-bus, 9-branch 69 kV subtransmission loop (Total_69kV_Loss_MWh) "
            "shall reflect actual hourly electrical operating conditions over H2 2027, including actual hourly active "
            "and reactive substation loads, third-party boundary wheeling transfers at Wildcat Creek and Meadow Lake, "
            "and actual in-service 69 kV network operating configurations. Under FERC Order "
            "888 and WBMPA's Open-Access Transmission Tariff with Wildcat Creek Rural Electric Cooperative, hourly "
            "incremental co-op wheeling losses equal total 69 kV network losses under actual operating flows minus "
            "counterfactual 69 kV network losses with Wildcat Creek Co-op wheeling absent "
            "(Incremental_Coop_Loss(t) = Loss_69kV_Full(t) - Loss_69kV_Without_Coop(t)). Incremental co-op loss "
            "recovery cost (Coop_Incremental_Wheeling_Loss_Cost_USD) is valued hour by hour at the hourly MISO "
            "Lafayette North CPNode LMP ($/MWh).",
            body,
        ),
        Paragraph("3. Statutory Filing Ratios and FY2028 Action Triggers", h_sec),
        Paragraph(
            "<b>3.1 Binding Ratio Definitions.</b> WBMPA's H2 2027 compliance submission shall compute the following "
            "four statutory metrics from the conformed totals above (embedded base power-cost rate = $53.65/MWh):",
            body,
        ),
    ])

    gate_rows = [
        ["Statutory Metric", "Binding Formula", "Trigger Bands & FY2028 Regulatory Action"],
        [
            "PCA_Tracker_Rate\n($/MWh)",
            "(Net_Wholesale_Energy_Cost_USD\n+ DER_Tariff_Settlement_USD\n- Coop_Incremental_Wheeling_Loss_Cost_USD)\n/ Calendarized_Retail_Sales_MWh\n- $53.65/MWh",
            "< -$1.00/MWh: File FAC Refund Credit\n-$1.00 to +$1.00/MWh (-1.00 <= r < +1.00): Routine Rollover / Hold\n>= +$1.00/MWh: File FAC Surcharge",
        ],
        [
            "DER_Cost_Shift_Ratio\n(%)",
            "100 x DER_Tariff_Settlement_USD\n/ Calendarized_Retail_Energy_Revenue_USD",
            "< 2.25%: Retain Standard SEA 309 Recovery\n>= 2.25%: Trigger IURC DER Re-Pricing",
        ],
        [
            "Coop_Wheeling_Loss_Surcharge\n($/MWh wheeled)",
            "Coop_Incremental_Wheeling_Loss_Cost_USD\n/ Metered_Coop_Wheeling_MWh",
            "< $2.35/MWh: Retain Base OATT Schedule\n>= $2.35/MWh: Invoke FERC Incremental-Loss Addendum",
        ],
        [
            "Agency_Native_UFE_Rate\n(%)",
            "100 x (Net_Native_Wholesale_Supply_MWh\n- Calendarized_Retail_Sales_MWh\n- DER_Net_Grid_Delivery_MWh\n- Total_69kV_Loss_MWh\n- Certified_12kV_Loss_MWh)\n/ Net_Native_Wholesale_Supply_MWh",
            "< 1.00%: Trigger Metering Accuracy Review\n1.00% to 3.00% (1.00 <= r < 3.00): Conformed / No Audit\n>= 3.00%: Trigger Mandatory IURC Distribution Audit",
        ],
    ]
    t_gates = Table(gate_rows, colWidths=[146, 168, 161])
    t_gates.setStyle(tbl_style)
    story.append(KeepTogether([t_gates, Spacer(1, 6)]))
    story.append(Paragraph(
        "IT IS SO ORDERED. Entered this 18th day of June, 2027, Indianapolis, Indiana. "
        "Docket Ref: IURC-46182-2027-0618 | Counsel of Record: Wayne Taggart, WBMPA Regulatory Affairs.",
        note,
    ))

    officepdf.build(
        path=path,
        story=story,
        title="IURC Cause No. 46182 Final Order and Compliance Filing Directives",
        author="Wayne Taggart",
        subject="Cause No. 46182 H2 2027 Energy Balance and Rate True-Up Directives",
        footer="IURC Cause No. 46182 - Wabash Basin Municipal Power Agency",
        created=dt.datetime(2027, 6, 14, 15, 22, 18, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2027, 6, 18, 19, 41, 6, tzinfo=dt.timezone.utc),
        producer="LibreOffice 26.2",
        header="INDIANA UTILITY REGULATORY COMMISSION | CAUSE NO. 46182",
        page_of=True,
    )


def _build_operations_memo(path):
    """Write wbmpa_metering_operations_memo.txt (authentic internal email handover thread, zero file manifest or method hints)."""
    text = """From:    Diane Whitaker <dwhitaker@wbmpa.org>
To:      Curtis Halvorsen <chalvorsen@wbmpa.org>
Cc:      Gerald Paddock <gpaddock@wbmpa.org>; Valerie Ostrowski <vostrowski@wbmpa.org>; Marilyn Novak <mnovak@wbmpa.org>
Date:    Fri, 21 Apr 2028 10:15:22 -0400
Subject: RE: H2 2027 IURC Cause 46182 filing folder - final S105 closeout complete

Curtis,

Everything from Metering, CIS, Settlements, and Substation Ops is now in the
shared H2 2027 compliance folder now that MISO posted the last December S105
resettlements earlier this week.

A few routine operational notes from the department exports:
- Marilyn pushed the full 2027 MISO settlement history (including earlier S7 and
  S55 postings alongside the final S105 closeout), the Zone 6 CPNode LMP XML,
  and the LRZ6 ancillary regulation clearing export from the market desk.
- My team pulled the 19-month CIS billing batches and AMI interval exports
  through January 2028 so every year-end staggered route had billed out, along
  with the annual joint-use pole-attachment rental register that Finance asked
  to keep in the same quarterly archive.
- Valerie uploaded the DER interconnection permit register, work-order transfer
  and modification extracts, monthly AMR billing ledger, Legacy NEM bank
  journal, rider enrollment workbook, and the 41-site inverter telemetry log.

Let us know before Tuesday's regulatory committee call if anything failed to
copy over.

Diane

------------------------------------------------------------------------
From:    Gerald Paddock <gpaddock@wbmpa.org>
To:      Diane Whitaker <dwhitaker@wbmpa.org>; Curtis Halvorsen <chalvorsen@wbmpa.org>
Cc:      Valerie Ostrowski <vostrowski@wbmpa.org>; Marilyn Novak <mnovak@wbmpa.org>
Date:    Thu, 20 Apr 2028 16:44:09 -0400
Subject: RE: H2 2027 IURC Cause 46182 filing folder - final S105 closeout complete

Diane / Curtis,

Substation Ops added the 69 kV network bus/branch register, hourly substation
SCADA loads, Wildcat Creek and Meadow Lake boundary interchange logs, thermal
tie-line monitor historian, 2027 switching/outage tickets, and the annual
power-transformer oil DGA lab results from our winter sampling round.

One reminder on our PI historian exports: all timestamps stay in local Eastern
time with explicit UTC offsets across the November DST fallback, and brief RTU
telemetry gaps during storm or cold-snap events are simply omitted from the
historian rows rather than padded with zeros.

Gerald
"""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_pack(out_dir, seed=core.DEFAULT_SEED):
    """Materialize all 20 target/ files and target.zip under out_dir from core.py."""
    world = core.generate_wbmpa_utility_database(seed)
    rng = np.random.default_rng(seed + 777)

    tdir = os.path.join(out_dir, "target")
    os.makedirs(tdir, exist_ok=True)

    # Clear stale files in target/
    for fn in os.listdir(tdir):
        fp = os.path.join(tdir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    # 1. Governing regulatory order PDF & operational memo
    _build_iurc_order_pdf(os.path.join(tdir, "iurc_cause_46182_filing_order.pdf"))
    _build_operations_memo(os.path.join(tdir, "wbmpa_metering_operations_memo.txt"))

    # 2. miso_wholesale_settlements_2027.csv (large messy CSV: ~13,200 rows across S7/S55/S105 + border days)
    # Distribute exact H2 2027 net_native_supply_mwh & net_wholesale_cost_usd across 4,416 H2 hours
    h2_base_load = np.sum(world["p_native_pq"], axis=1)
    h2_raw_sup = h2_base_load * (1.0 + 0.036)
    h2_sup_hr = h2_raw_sup * (world["net_native_supply_mwh"] / float(np.sum(h2_raw_sup)))
    h2_raw_cost = h2_sup_hr * world["lmp_h2_hr"]
    h2_cost_hr = h2_raw_cost * (world["net_wholesale_cost_usd"] / float(np.sum(h2_raw_cost)))
    h2_coop_hr = world["p_coop_mw"]
    h2_wind_hr = world["p_wind_mw"]
    h2_bulk_hr = h2_sup_hr + h2_coop_hr + h2_wind_hr

    # Include 3 border days before (2027-06-28..30) and 3 border days after (2028-01-01..03) -> 4,560 hours
    border_pre = 72
    border_post = 72
    miso_rows = []
    notes_pool = [
        "MISO final meter tie-out", "Standard settlement batch", "Interchange verified",
        "Automated meter upload", "CPNode schedule confirmed", "",
    ]
    sid_counter = 410820
    for rel_h in range(-border_pre, core.N_H2_HOURS + border_post):
        abs_h = core.H2_2027_H0 + rel_h
        ts_local = _local_iso(abs_h)
        est_d = _est_dt(abs_h).date()
        if 0 <= rel_h < core.N_H2_HOURS:
            sup_s105 = float(h2_sup_hr[rel_h])
            cost_s105 = float(h2_cost_hr[rel_h])
            lmp_s105 = float(world["lmp_h2_hr"][rel_h])
            coop_s105 = float(h2_coop_hr[rel_h])
            bulk_s105 = float(h2_bulk_hr[rel_h])
        else:
            ref_h = 0 if rel_h < 0 else (core.N_H2_HOURS - 1)
            jitter = float(rng.normal(1.0, 0.035))
            sup_s105 = float(h2_sup_hr[ref_h] * jitter)
            lmp_s105 = float(max(16.0, world["lmp_h2_hr"][ref_h] * rng.normal(1.0, 0.06)))
            cost_s105 = float(sup_s105 * lmp_s105 * 0.88)
            coop_s105 = float(h2_coop_hr[ref_h] * rng.normal(1.0, 0.04))
            bulk_s105 = float(sup_s105 + coop_s105 + h2_wind_hr[ref_h])

        # S7 preliminary (present on ~97% of hours, winter meter-restatement bias +1.8% to -2.4%)
        if rng.random() < 0.972:
            sid_counter += int(rng.integers(1, 5))
            s7_mult = 1.0 + (0.022 if est_d.month in (11, 12) else -0.014) + float(rng.normal(0.0, 0.008))
            lmp_s7 = max(14.0, lmp_s105 * (1.0 + float(rng.normal(0.008, 0.015))))
            miso_rows.append((
                "MISO-%d" % sid_counter, ts_local, "S7",
                (est_d + dt.timedelta(days=7)).isoformat(),
                "MISO.WBMPA.LAFNORTH",
                "%.6f" % (bulk_s105 * s7_mult),
                "%.6f" % (sup_s105 * s7_mult),
                "%.4f" % (cost_s105 * s7_mult * 1.012),
                "%.6f" % lmp_s7,
                "%.6f" % (coop_s105 * (1.0 + float(rng.normal(0.0, 0.011)))),
                "" if rng.random() < 0.025 else "Preliminary meter estimate",
            ))
        # S55 intermediate (present on ~91% of hours)
        if rng.random() < 0.914:
            sid_counter += int(rng.integers(1, 5))
            s55_mult = 1.0 + float(rng.normal(-0.004, 0.005))
            miso_rows.append((
                "MISO-%d" % sid_counter, ts_local, "S55",
                (est_d + dt.timedelta(days=55)).isoformat(),
                "MISO.WBMPA.LAFNORTH",
                "%.6f" % (bulk_s105 * s55_mult),
                "%.6f" % (sup_s105 * s55_mult),
                "%.4f" % (cost_s105 * s55_mult),
                "%.6f" % (lmp_s105 * (1.0 + float(rng.normal(0.0, 0.004)))),
                "%.6f" % (coop_s105 * (1.0 + float(rng.normal(0.0, 0.004)))),
                "" if rng.random() < 0.022 else "Intermediate resettlement",
            ))
        # S105 final (canonical, 100% present for all 4,416 H2 hours; exact sum!)
        sid_counter += int(rng.integers(1, 5))
        note_s105 = "" if rng.random() < 0.021 else notes_pool[int(rng.integers(0, len(notes_pool) - 1))]
        post_d = est_d + dt.timedelta(days=105)
        miso_rows.append((
            "MISO-%d" % sid_counter, ts_local, "S105", post_d.isoformat(),
            "MISO.WBMPA.LAFNORTH",
            "%.6f" % bulk_s105,
            "%.6f" % sup_s105,
            "%.4f" % cost_s105,
            "%.6f" % lmp_s105,
            "%.6f" % coop_s105,
            note_s105,
        ))

    with open(os.path.join(tdir, "miso_wholesale_settlements_2027.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "settlement_id", "operating_ts_local", "statement_vintage", "posted_date", "cpnode_id",
            "bulk_injection_mwh", "net_native_supply_mwh", "wholesale_energy_cost_usd",
            "lmp_usd_mwh", "metered_coop_wheeling_mwh", "settlement_note",
        ])
        w.writerows(miso_rows)

    # 3. cis_standard_billing_2026_2028.csv (large messy CSV: ~21,400 premise-batch rows across 67 staggered routes!)
    # Map each route_id from core.py to realistic non-uniform county/district route labels and unequal batch counts
    unique_routes = sorted({cy["route_id"] for cy in world["cycles"]})
    county_tags = ["TIPP", "CARR", "CLNT", "LAFW", "DELP", "FRNK"]
    route_display = {}
    route_batches = {}
    rt_num = 104
    for r_orig in unique_routes:
        rt_num += int(rng.integers(2, 11))
        ctag = county_tags[int(rng.integers(0, len(county_tags)))]
        route_display[r_orig] = "%s-%03d" % (ctag, rt_num)
        # Unequal number of transformer-zone premise batches per route (19 to 37) -> ~21,400 organic rows total
        route_batches[r_orig] = int(rng.integers(19, 38))

    cis_rows = []
    batch_seq = 700112
    audit_notes = ["AMR read validated", "Field handheld upload", "Standard cycle close", "Re-read cleared", ""]
    for cy in world["cycles"]:
        r_orig = cy["route_id"]
        r_disp = route_display[r_orig]
        n_b = route_batches[r_orig]
        # Asymmetric Dirichlet shares summing strictly to 1.0 -> sum of premise batches == cy["billed_mwh"] exactly!
        shares = rng.dirichlet(np.full(n_b, 2.4))
        raw_vals = [round(cy["billed_mwh"] * float(s), 4) for s in shares]
        # Absorb rounding residual on largest batch so route-cycle sum equals cy["billed_mwh"] to 1e-4 MWh
        idx_max = int(np.argmax(raw_vals))
        raw_vals[idx_max] = round(cy["billed_mwh"] - sum(raw_vals) + raw_vals[idx_max], 4)

        d_start = _day_date(cy["start_day"])
        d_end_incl = _day_date(cy["end_day"] - 1)
        svc_days = int(cy["end_day"] - cy["start_day"])
        post_date = min(dt.date(2028, 2, 3), _day_date(cy["end_day"]) + dt.timedelta(days=2))
        for b_i, mwh_b in enumerate(raw_vals):
            batch_seq += int(rng.integers(1, 7))
            anote = "" if rng.random() < 0.022 else audit_notes[int(rng.integers(0, len(audit_notes) - 1))]
            cis_rows.append((
                "CIS-%d" % batch_seq,
                r_disp,
                "%s-Z%02d" % (r_disp, b_i + 1),
                cy["rate_class"],
                d_start.isoformat(),
                d_end_incl.isoformat(),
                svc_days,
                post_date.isoformat(),
                "%.4f" % mwh_b,
                anote,
            ))

    with open(os.path.join(tdir, "cis_standard_billing_2026_2028.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "billing_batch_id", "route_id", "meter_book_zone", "rate_class",
            "cycle_start_date", "cycle_end_date", "service_days", "bill_post_date",
            "billed_mwh", "audit_note",
        ])
        w.writerows(cis_rows)

    # 4. ami_class_interval_reads_2026_2028.ndjson (~151,500 organic meter-day records across 268 sampled AMI meters)
    total_ami_meters = sum(world["ami_sample_daily"][c]["meter_daily"].shape[0] for c in core.CLASSES)
    all_ami_ids = _non_step_ids(rng, "AMI", total_ami_meters, start=20114, step_lo=3, step_hi=23)
    ami_cursor = 0
    comm_channels = ["RF-Mesh-900", "Cellular-LTE", "PLC-Substation"]
    with open(os.path.join(tdir, "ami_class_interval_reads_2026_2028.ndjson"), "w", encoding="utf-8", newline="\n") as fh:
        for c in core.CLASSES:
            sam = world["ami_sample_daily"][c]
            M, mask = sam["meter_daily"], sam["obs_mask"]
            n_m = M.shape[0]
            cls_ids = all_ami_ids[ami_cursor:ami_cursor + n_m]
            ami_cursor += n_m
            for m_i in range(n_m):
                mid = cls_ids[m_i]
                ch = comm_channels[int(rng.integers(0, len(comm_channels)))]
                for d in range(core.N_DAYS):
                    if not mask[m_i, d]:
                        continue
                    rec = {
                        "meter_id": mid,
                        "rate_class": c,
                        "service_date": _day_date(d).isoformat(),
                        "daily_kwh": round(float(M[m_i, d]), 4),
                        "comm_channel": None if rng.random() < 0.021 else ch,
                    }
                    fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # 5. Permuted non-stride DER account IDs (fixes duplicate-auditor advisory #4: zero k % 8 == 0 stride!)
    der_accts = world["der_accounts"]
    der_disp_ids = _non_step_ids(rng, "WBMPA-DER", len(der_accts), start=1103, step_lo=2, step_hi=15)
    der_id_map = {a["account_id"]: der_disp_ids[idx] for idx, a in enumerate(der_accts)}
    # Order records by displayed account_id so original generation index k is completely invisible!
    der_order = sorted(range(len(der_accts)), key=lambda idx: der_disp_ids[idx])

    # Pre-assign authentic original interconnection dates & modification event dates
    der_meta = {}
    for idx in der_order:
        a = der_accts[idx]
        disp_id = der_disp_ids[idx]
        if a["interconn_pre2022"]:
            # 2016-04-01 through 2022-06-18 (strictly before 2022-07-01!)
            d_off = int(rng.integers(0, (dt.date(2022, 6, 18) - dt.date(2016, 4, 1)).days))
            ic_date = dt.date(2016, 4, 1) + dt.timedelta(days=d_off)
        else:
            # 2022-07-15 through 2026-11-20 (strictly on/after 2022-07-01, active before H1 2027!)
            d_off = int(rng.integers(0, (dt.date(2026, 11, 20) - dt.date(2022, 7, 15)).days))
            ic_date = dt.date(2022, 7, 15) + dt.timedelta(days=d_off)
        sched = "GS-DER" if a["kw_ac"] >= 75.0 else "RS-DER"
        # Recover exact contracted DR kW and PF monthly bonus from month 0 (Jul 2027, event mult = 1.45)
        mr0 = a["monthly"][0]
        dr_kw = mr0["dr_credit_usd"] / (8.40 * 1.45)
        pf_usd = mr0["pf_credit_usd"]
        der_meta[idx] = {
            "disp_id": disp_id,
            "ic_date": ic_date,
            "sched": sched,
            "dr_kw": dr_kw,
            "pf_usd": pf_usd,
        }

    # 5a. der_interconnection_permits.tsv (318 rows, zero active_regime column)
    permit_seq = 50214
    with open(os.path.join(tdir, "der_interconnection_permits.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "account_id", "permit_number", "substation_bus", "tariff_schedule",
            "retail_rate_usd_mwh", "nameplate_kw_ac", "original_interconnection_date", "purpa_qf_ppa_status",
        ])
        for idx in der_order:
            a = der_accts[idx]
            dm = der_meta[idx]
            permit_seq += int(rng.integers(1, 9))
            w.writerow([
                dm["disp_id"],
                "ICP-%d-%05d" % (dm["ic_date"].year, permit_seq),
                core.BUS_NAMES[a["bus_idx"]],
                dm["sched"],
                "%.2f" % a["retail_rate"],
                "%.2f" % a["kw_ac"],
                dm["ic_date"].isoformat(),
                "Y" if a["orig_regime"] == "PURPA_QF" else "N",
            ])

    # 5b. der_account_transfers_and_modifications.tsv (organic permit, storage, and ownership-transfer events)
    mod_rows = []
    ev_seq = 88103
    for idx in der_order:
        a = der_accts[idx]
        dm = der_meta[idx]
        is_forf = (a["exp_pct"] > 10.0) or a["batt_export"] or a["owner_transfer"]
        if a["orig_regime"] == "PURPA_QF":
            continue
        if is_forf and a["interconn_pre2022"]:
            f_mo = a["forfeit_month"] or 0
            if f_mo == 0:
                # Effective on or before 2027-07 (2023-08-01 .. 2027-07-24)
                lo_d = max(dt.date(2023, 8, 1), dm["ic_date"] + dt.timedelta(days=120))
                span = max(1, (dt.date(2027, 7, 24) - lo_d).days)
                ev_date = lo_d + dt.timedelta(days=int(rng.integers(0, span)))
            else:
                yr, mo = map(int, core.H2_MONTH_NAMES[f_mo].split("-"))
                ev_date = dt.date(yr, mo, int(rng.integers(3, 25)))
            ev_seq += int(rng.integers(2, 13))
            if a["exp_pct"] > 10.0:
                mod_rows.append((
                    "MOD-%d" % ev_seq, dm["disp_id"], ev_date.isoformat(),
                    "INVERTER_MODIFICATION", "%.2f" % a["exp_pct"], "N",
                    "WO-INV-%05d" % int(rng.integers(10000, 99999)),
                ))
            elif a["batt_export"]:
                mod_rows.append((
                    "MOD-%d" % ev_seq, dm["disp_id"], ev_date.isoformat(),
                    "STORAGE_ADDENDUM", "0.00", "Y",
                    "WO-ESS-%05d" % int(rng.integers(10000, 99999)),
                ))
            elif a["owner_transfer"]:
                mod_rows.append((
                    "MOD-%d" % ev_seq, dm["disp_id"], ev_date.isoformat(),
                    "ACCOUNT_HOLDER_TRANSFER", "", "",
                    "WO-TRF-%05d" % int(rng.integers(10000, 99999)),
                ))
        elif a["interconn_pre2022"] and a["exp_pct"] > 0.0:
            # Non-forfeiting minor inverter repair/replacement <= 8.2% (does NOT trigger forfeiture!)
            lo_d = max(dt.date(2023, 5, 1), dm["ic_date"] + dt.timedelta(days=90))
            span = max(1, (dt.date(2027, 11, 15) - lo_d).days)
            ev_date = lo_d + dt.timedelta(days=int(rng.integers(0, span)))
            ev_seq += int(rng.integers(2, 13))
            mod_rows.append((
                "MOD-%d" % ev_seq, dm["disp_id"], ev_date.isoformat(),
                "INVERTER_MODIFICATION", "%.2f" % a["exp_pct"], "N",
                "WO-INV-%05d" % int(rng.integers(10000, 99999)),
            ))
        elif a["interconn_pre2022"] and rng.random() < 0.16:
            # Non-exporting backup-only storage addendum (grid_export_enabled = N -> does NOT forfeit!)
            lo_d = max(dt.date(2024, 2, 1), dm["ic_date"] + dt.timedelta(days=90))
            span = max(1, (dt.date(2027, 10, 20) - lo_d).days)
            ev_date = lo_d + dt.timedelta(days=int(rng.integers(0, span)))
            ev_seq += int(rng.integers(2, 13))
            mod_rows.append((
                "MOD-%d" % ev_seq, dm["disp_id"], ev_date.isoformat(),
                "STORAGE_ADDENDUM", "0.00", "N",
                "WO-ESS-%05d" % int(rng.integers(10000, 99999)),
            ))
        elif (not a["interconn_pre2022"]) and a["batt_export"]:
            # Post-2022 EDG site that also added exporting storage
            lo_d = min(dt.date(2027, 6, 15), dm["ic_date"] + dt.timedelta(days=30))
            span = max(1, (dt.date(2027, 11, 15) - lo_d).days)
            ev_date = lo_d + dt.timedelta(days=int(rng.integers(0, span)))
            ev_seq += int(rng.integers(2, 13))
            mod_rows.append((
                "MOD-%d" % ev_seq, dm["disp_id"], ev_date.isoformat(),
                "STORAGE_ADDENDUM", "0.00", "Y",
                "WO-ESS-%05d" % int(rng.integers(10000, 99999)),
            ))

    mod_rows.sort(key=lambda r: (r[2], r[1]))
    with open(os.path.join(tdir, "der_account_transfers_and_modifications.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "event_id", "account_id", "event_date", "event_type",
            "expansion_pct", "grid_export_enabled", "work_order_ref",
        ])
        w.writerows(mod_rows)

    # 5c. der_billing_ledger_2026_2028.csv (full 19-month 2026-07..2028-01 archive + exact H2 2027 AMR rows!)
    pre_months = (
        "2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12",
        "2027-01", "2027-02", "2027-03", "2027-04", "2027-05", "2027-06",
    )
    post_months = ("2028-01",)
    month_end_days = {
        "2026-07": "2026-07-31", "2026-08": "2026-08-31", "2026-09": "2026-09-30",
        "2026-10": "2026-10-31", "2026-11": "2026-11-30", "2026-12": "2026-12-31",
        "2027-01": "2027-01-31", "2027-02": "2027-02-28", "2027-03": "2027-03-31",
        "2027-04": "2027-04-30", "2027-05": "2027-05-31", "2027-06": "2027-06-30",
        "2027-07": "2027-07-31", "2027-08": "2027-08-31", "2027-09": "2027-09-30",
        "2027-10": "2027-10-31", "2027-11": "2027-11-30", "2027-12": "2027-12-31",
        "2028-01": "2028-01-31",
    }
    der_notes = ["AMR cycle verified", "Auto-synced read", "Rider adjustment posted", ""]
    der_ledger_rows = []
    for idx in der_order:
        a = der_accts[idx]
        dm = der_meta[idx]
        ic_ym = dm["ic_date"].strftime("%Y-%m")
        avg_b = float(np.mean([mr["billed_mwh"] for mr in a["monthly"]]))
        avg_c = float(np.mean([mr["total_rider_credit_usd"] for mr in a["monthly"]]))
        for m_i, ym in enumerate(pre_months):
            if ym < ic_ym or rng.random() < 0.025:
                continue
            cal_m = int(ym.split("-")[1])
            seas = 1.08 if cal_m in (1, 2, 12) else (0.86 if cal_m in (4, 5) else 0.98)
            cred_seas = 1.12 if cal_m in (5, 6, 7, 8) else 0.86
            der_ledger_rows.append((
                dm["disp_id"], ym, dm["sched"],
                "%.6f" % max(0.0, avg_b * seas * float(rng.normal(1.0, 0.085))),
                "%.4f" % max(0.0, avg_c * cred_seas * float(rng.normal(1.0, 0.075))),
                month_end_days[ym],
                "" if rng.random() < 0.023 else der_notes[int(rng.integers(0, len(der_notes) - 1))],
            ))
        # Exact H2 2027 rows directly from core.py!
        for mr in a["monthly"]:
            ym = core.H2_MONTH_NAMES[mr["month_idx"]]
            der_ledger_rows.append((
                dm["disp_id"], ym, dm["sched"],
                "%.6f" % mr["billed_mwh"],
                "%.4f" % mr["total_rider_credit_usd"],
                month_end_days[ym],
                "" if rng.random() < 0.022 else der_notes[int(rng.integers(0, len(der_notes) - 1))],
            ))
        # Post-period 2028-01 billing cycle
        for ym in post_months:
            der_ledger_rows.append((
                dm["disp_id"], ym, dm["sched"],
                "%.6f" % max(0.0, a["monthly"][-1]["billed_mwh"] * float(rng.normal(1.03, 0.06))),
                "%.4f" % max(0.0, a["monthly"][-1]["total_rider_credit_usd"] * float(rng.normal(0.96, 0.06))),
                month_end_days[ym],
                "" if rng.random() < 0.022 else der_notes[int(rng.integers(0, len(der_notes) - 1))],
            ))

    with open(os.path.join(tdir, "der_billing_ledger_2026_2028.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "account_id", "billing_month", "tariff_schedule_code",
            "billed_mwh", "total_rider_credit_usd", "amr_read_date", "ledger_note",
        ])
        w.writerows(der_ledger_rows)

    # 5d. nem_credit_bank_journal_2027.csv (full CY 2027 Legacy NEM ledger: H1 spring surplus deposits + exact H2 rows!)
    bank_rows = []
    j_seq = 30140
    h1_bank_months = ("2027-01", "2027-02", "2027-03", "2027-04", "2027-05", "2027-06")
    for idx in der_order:
        a = der_accts[idx]
        dm = der_meta[idx]
        if a["bank_start_mwh"] <= 0.0 and not any(mr["active_mode"] == "Legacy_NEM" for mr in a["monthly"]):
            continue
        # Reconstruct realistic H1 2027 winter drawdowns + sunny Apr-Jun surplus deposits closing at exact bank_start_mwh
        target_jul_open = float(a["bank_start_mwh"])
        if target_jul_open > 1e-6:
            jan_open = round(target_jul_open * float(rng.uniform(0.08, 0.22)), 6)
            w_draw1 = round(min(jan_open * 0.55, jan_open * float(rng.uniform(0.30, 0.60))), 6)
            w_draw2 = round(min((jan_open - w_draw1) * 0.65, (jan_open - w_draw1) * float(rng.uniform(0.25, 0.65))), 6)
            bal_h1 = jan_open
            h1_need = max(0.0, target_jul_open - (jan_open - w_draw1 - w_draw2))
            spr_w = rng.dirichlet([1.2, 2.6, 3.8, 4.1])  # Mar..Jun solar build-up
            for hm_i, ym in enumerate(h1_bank_months):
                op_h1 = bal_h1
                if hm_i == 0:
                    dep_h1, red_h1 = 0.0, w_draw1
                elif hm_i == 1:
                    dep_h1, red_h1 = 0.0, w_draw2
                elif hm_i < 5:
                    dep_h1, red_h1 = round(h1_need * float(spr_w[hm_i - 2]), 6), 0.0
                else:
                    dep_h1, red_h1 = max(0.0, target_jul_open - op_h1), 0.0
                cl_h1 = op_h1 + dep_h1 - red_h1
                bal_h1 = cl_h1
                j_seq += int(rng.integers(1, 5))
                bank_rows.append((
                    dm["disp_id"], ym,
                    "%.6f" % op_h1, "%.6f" % dep_h1, "%.6f" % red_h1, "%.6f" % cl_h1,
                    "NEM-JB-%05d" % j_seq,
                ))
        bal = a["bank_start_mwh"]
        for mr in a["monthly"]:
            if mr["active_mode"] != "Legacy_NEM" and mr["bank_dep_mwh"] == 0.0 and mr["bank_red_mwh"] == 0.0:
                continue
            ym = core.H2_MONTH_NAMES[mr["month_idx"]]
            op_bal = bal
            dep = mr["bank_dep_mwh"]
            red = mr["bank_red_mwh"]
            cl_bal = op_bal + dep - red
            bal = cl_bal
            j_seq += int(rng.integers(1, 5))
            bank_rows.append((
                dm["disp_id"], ym,
                "%.6f" % op_bal,
                "%.6f" % dep,
                "%.6f" % red,
                "%.6f" % cl_bal,
                "NEM-JB-%05d" % j_seq,
            ))

    with open(os.path.join(tdir, "nem_credit_bank_journal_2027.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "account_id", "billing_month", "opening_bank_mwh", "bank_deposit_mwh",
            "bank_redemption_mwh", "closing_bank_mwh", "journal_batch_id",
        ])
        w.writerows(bank_rows)

    # 5e. commercial_demand_riders_2027.xlsx (2 sheets, cached formula values, normalized via postprocess.normalize_ooxml)
    wb_dr = Workbook()
    ws_enr = wb_dr.active
    ws_enr.title = "Enrolled_Accounts"
    ws_enr.append([
        "account_id", "tariff_schedule", "contracted_dr_kw", "pf_compliance_bonus_usd_mo",
        "rider_effective_date", "program_tier",
    ])
    for idx in der_order:
        dm = der_meta[idx]
        if dm["dr_kw"] <= 1e-9 and dm["pf_usd"] <= 1e-9:
            continue
        eff_d = max(dt.date(2025, 1, 1), dm["ic_date"]).isoformat()
        tier = "Tier-A Curtailable" if dm["dr_kw"] >= 90.0 else "Tier-B General"
        ws_enr.append([
            dm["disp_id"], dm["sched"], round(dm["dr_kw"], 6), round(dm["pf_usd"], 6), eff_d, tier,
        ])
    _style_wb_sheet(
        ws_enr,
        {"A": 18, "B": 16, "C": 18, "D": 24, "E": 20, "F": 20},
        num_fmts={3: "#,##0.00", 4: "$#,##0.00"},
    )

    ws_sch = wb_dr.create_sheet("Monthly_DR_Schedule")
    ws_sch.append([
        "billing_month", "dr_base_rate_usd_kw_mo", "event_tier_multiplier",
        "called_events_count", "effective_dr_rate_usd_kw_mo",
    ])
    called_counts = [4, 5, 1, 0, 1, 4]
    dr_cache = {}
    for m_i, ym in enumerate(core.H2_MONTH_NAMES):
        mult = 1.45 if m_i in (0, 1, 5) else 0.55
        r_no = m_i + 2
        ws_sch.append([ym, 8.40, mult, called_counts[m_i], "=B%d*C%d" % (r_no, r_no)])
        dr_cache["E%d" % r_no] = round(8.40 * mult, 6)
    _style_wb_sheet(
        ws_sch,
        {"A": 16, "B": 22, "C": 22, "D": 20, "E": 26},
        num_fmts={2: "$#,##0.00", 3: "0.00", 4: "#,##0", 5: "$#,##0.00"},
    )
    dr_xlsx_path = os.path.join(tdir, "commercial_demand_riders_2027.xlsx")
    wb_dr.save(dr_xlsx_path)
    _cache_xlsx_values(dr_xlsx_path, {2: dr_cache})
    postprocess.normalize_ooxml(
        dr_xlsx_path,
        creator="Valerie Ostrowski",
        last_by="Valerie Ostrowski",
        created="2027-06-28T14:18:12Z",
        modified="2028-01-12T16:42:30Z",
        title="WBMPA H2 2027 Demand Response and Power Factor Rider Schedule",
        excel=True,
        company=ORG,
    )

    # 5f. miso_node_lmp_monthly_2027.xml (full CY 2027 monthly CPNode averages + 4,416 hourly H2 2027 LMPs; no retail fields!)
    root = ET.Element("MISOCPNodeLMPStatement", {
        "cpnode": "MISO.WBMPA.LAFNORTH",
        "zone": "LRZ6",
        "currency": "USD",
        "unit": "USD_per_MWh",
        "period": "CY2027_EST",
        "as_of": "2028-04-17",
    })
    msum = ET.SubElement(root, "MonthlyAverages")
    h1_lmp_specs = [
        ("2027-01", 744, 47.82), ("2027-02", 672, 43.15), ("2027-03", 744, 34.90),
        ("2027-04", 720, 31.42), ("2027-05", 744, 36.18), ("2027-06", 720, 44.65),
    ]
    for ym, hrs, val in h1_lmp_specs:
        ET.SubElement(msum, "Month", {
            "billing_month": ym,
            "hours": str(hrs),
            "avg_lmp_usd_mwh": "%.6f" % (val + float(rng.normal(0.0, 0.35))),
        })
    for m_i, ym in enumerate(core.H2_MONTH_NAMES):
        d0, d1 = core.H2_MONTH_BOUNDS[m_i]
        ET.SubElement(msum, "Month", {
            "billing_month": ym,
            "hours": str((d1 - d0) * 24),
            "avg_lmp_usd_mwh": "%.6f" % float(world["lmp_h2_month"][m_i]),
        })
    hser = ET.SubElement(root, "HourlySettlementLMP")
    for h_i in range(core.N_H2_HOURS):
        abs_h = core.H2_2027_H0 + h_i
        ET.SubElement(hser, "Hour", {
            "est_timestamp": _est_dt(abs_h).isoformat(),
            "lmp_usd_mwh": "%.6f" % float(world["lmp_h2_hr"][h_i]),
        })
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(
        os.path.join(tdir, "miso_node_lmp_monthly_2027.xml"),
        encoding="utf-8",
        xml_declaration=True,
    )

    # 5g. der_inverter_telemetry_log_2027.ndjson (41 non-stride telemetry sites across H2 2027)
    # Reverse flow has realistic monthly seasonal variation on Legacy NEM too (never leaks active_regime!).
    nem_mo_curve = (1.26, 1.18, 0.94, 0.71, 0.48, 0.37)
    with open(os.path.join(tdir, "der_inverter_telemetry_log_2027.ndjson"), "w", encoding="utf-8", newline="\n") as fh:
        for idx in der_order:
            a = der_accts[idx]
            if not a["has_telemetry"]:
                continue
            dm = der_meta[idx]
            for mr in a["monthly"]:
                ym = core.H2_MONTH_NAMES[mr["month_idx"]]
                if mr["active_mode"] == "EDG":
                    rev_exp = mr["true_edg_export_mwh"]
                    fwd_imp = mr["billed_mwh"]
                elif mr["active_mode"] == "Legacy_NEM":
                    # Realistic physical hourly reverse flow on BTM solar inverter with organic monthly irradiance variation
                    mo_s = nem_mo_curve[mr["month_idx"]] * float(rng.uniform(0.89, 1.11))
                    rev_exp = max(0.0, -mr["true_net_mwh"]) + 0.14 * a["kw_ac"] * mo_s / 10.0
                    fwd_imp = max(0.0, mr["true_net_mwh"] + rev_exp)
                else:
                    # PURPA QF: dedicated wholesale generator meter -> zero BTM reverse flow on premise meter
                    rev_exp = 0.0
                    fwd_imp = mr["billed_mwh"]
                rec = {
                    "account_id": dm["disp_id"],
                    "billing_month": ym,
                    "measured_forward_import_mwh": round(float(fwd_imp), 5),
                    "measured_reverse_export_mwh": round(float(rev_exp), 5),
                    "measured_net_exchange_mwh": round(float(mr["true_net_mwh"]), 5),
                    "inverter_comm_uptime_pct": round(float(rng.uniform(97.8, 99.9)), 2),
                }
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # 6. substation_69kv_bus_loads_2027.csv (large messy CSV #2: ~25,884 organic rows, mixed EDT/EST timestamps)
    # Build smooth continuous substation temperatures with per-bus microclimate offsets + AR(1) synoptic weather noise!
    scada_mask = world["scada_obs_mask"]
    h2_temp_raw = world["temp_hr_f"][core.H2_2027_H0:core.H2_2027_H1]
    # Smooth daily baseline transition across midnight so there is zero abrupt step at 00:00 EST
    t_days = np.arange(core.N_H2_DAYS)
    t_hrs_cont = np.arange(core.N_H2_HOURS) / 24.0
    daily_mean_t = np.array([float(np.mean(h2_temp_raw[d * 24:(d + 1) * 24])) for d in range(core.N_H2_DAYS)])
    smooth_base_t = np.interp(t_hrs_cont, t_days + 0.5, daily_mean_t)
    hod_h2 = np.arange(core.N_H2_HOURS) % 24
    diurnal_t = 7.4 * np.sin(2.0 * np.pi * (hod_h2 - 9.2) / 24.0) - 1.3 * np.sin(4.0 * np.pi * (hod_h2 - 5.0) / 24.0)
    bus_temp_offsets = np.array([-0.72, 0.38, 0.94, -0.31, -1.08, 0.24])
    bus_ar1 = np.zeros((core.N_H2_HOURS, core.N_BUS - 1), dtype=float)
    syn_err = 0.0
    for h_i in range(core.N_H2_HOURS):
        syn_err = 0.94 * syn_err + float(rng.normal(0.0, 0.65))
        if h_i == 0:
            bus_ar1[h_i] = syn_err + rng.normal(0.0, 0.35, core.N_BUS - 1)
        else:
            bus_ar1[h_i] = 0.82 * (bus_ar1[h_i - 1] - syn_err * 0.82) + syn_err + rng.normal(0.0, 0.28, core.N_BUS - 1)
    q_codes = ["GOOD", "GOOD", "GOOD", "SCADA_OK", ""]
    with open(os.path.join(tdir, "substation_69kv_bus_loads_2027.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "operating_ts_local", "bus_idx", "bus_name",
            "native_load_mw", "native_reactive_mvar", "substation_temp_f", "scada_quality_code",
        ])
        for h_i in range(core.N_H2_HOURS):
            if not scada_mask[h_i]:
                continue
            ts_loc = _local_iso(core.H2_2027_H0 + h_i)
            t_base_h = float(smooth_base_t[h_i] + diurnal_t[h_i])
            for pq_j in range(core.N_BUS - 1):
                b_idx = pq_j + 1
                qc = "" if rng.random() < 0.021 else q_codes[int(rng.integers(0, len(q_codes) - 1))]
                tf_bus = t_base_h + float(bus_temp_offsets[pq_j]) + float(bus_ar1[h_i, pq_j])
                w.writerow([
                    ts_loc,
                    b_idx,
                    core.BUS_NAMES[b_idx],
                    "%.5f" % float(world["obs_p_native"][h_i, pq_j]),
                    "%.5f" % float(world["obs_q_native"][h_i, pq_j]),
                    "%.2f" % tf_bus,
                    qc,
                ])

    # 7. wheeling_interchange_2027.csv (~8,628 organic rows aligned to scada_obs_mask)
    with open(os.path.join(tdir, "wheeling_interchange_2027.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "operating_ts_local", "interchange_party", "tie_bus_idx", "tie_bus_name",
            "active_power_mw", "reactive_power_mvar", "oatt_schedule_ref",
        ])
        for h_i in range(core.N_H2_HOURS):
            if not scada_mask[h_i]:
                continue
            ts_loc = _local_iso(core.H2_2027_H0 + h_i)
            w.writerow([
                ts_loc, "Wildcat_Creek_Coop", 4, core.BUS_NAMES[4],
                "%.5f" % float(world["obs_p_coop"][h_i]),
                "%.5f" % float(world["obs_q_coop"][h_i]),
                "OATT-WC-0888",
            ])
            w.writerow([
                ts_loc, "Meadow_Lake_Wind_IPP", 6, core.BUS_NAMES[6],
                "%.5f" % float(world["obs_p_wind"][h_i]),
                "%.5f" % float(world["obs_q_wind"][h_i]),
                "GIA-MLW-2024",
            ])

    # 8. subtransmission_network_register.xlsx (2 sheets, normalized via postprocess.normalize_ooxml)
    wb_net = Workbook()
    ws_bus = wb_net.active
    ws_bus.title = "Bus_Register"
    ws_bus.append([
        "bus_idx", "bus_name", "nominal_kv", "bus_type",
        "regulated_v_pu", "base_mva", "substation_county",
    ])
    for b_idx, b_name in enumerate(core.BUS_NAMES):
        ws_bus.append([
            b_idx, b_name, core.V_BASE_KV,
            "SLACK" if b_idx == 0 else "PQ",
            1.025 if b_idx == 0 else None,
            core.S_BASE_MVA,
            BUS_COUNTIES[b_idx],
        ])
    _style_wb_sheet(
        ws_bus,
        {"A": 10, "B": 28, "C": 13, "D": 11, "E": 16, "F": 12, "G": 18},
        num_fmts={1: "0", 3: "0.0", 5: "0.000", 6: "0.0"},
    )

    ws_br = wb_net.create_sheet("Branch_Impedances")
    ws_br.append([
        "branch_id", "from_bus_idx", "to_bus_idx", "from_bus_name", "to_bus_name",
        "r_ohm", "x_ohm", "r_pu", "x_pu", "conductor_spec", "length_miles", "thermal_rating_mva",
    ])
    z_base_net = (core.V_BASE_KV ** 2) / core.S_BASE_MVA
    br_cache = {}
    for e_i, (fi, ti, ro, xo, cspec, miles) in enumerate(core.NETWORK_BRANCHES):
        r_no = e_i + 2
        ws_br.append([
            BRANCH_IDS[e_i], fi, ti, core.BUS_NAMES[fi], core.BUS_NAMES[ti],
            ro, xo,
            "=F%d/((69^2)/100)" % r_no,
            "=G%d/((69^2)/100)" % r_no,
            cspec, miles, BRANCH_RATINGS_MVA[e_i],
        ])
        br_cache["H%d" % r_no] = round(ro / z_base_net, 8)
        br_cache["I%d" % r_no] = round(xo / z_base_net, 8)
    _style_wb_sheet(
        ws_br,
        {"A": 11, "B": 13, "C": 11, "D": 26, "E": 26, "F": 10, "G": 10, "H": 12, "I": 12, "J": 22, "K": 13, "L": 18},
        num_fmts={2: "0", 3: "0", 6: "0.00", 7: "0.00", 8: "0.00000", 9: "0.00000", 11: "0.0", 12: "0.0"},
    )
    net_xlsx_path = os.path.join(tdir, "subtransmission_network_register.xlsx")
    wb_net.save(net_xlsx_path)
    _cache_xlsx_values(net_xlsx_path, {2: br_cache})
    postprocess.normalize_ooxml(
        net_xlsx_path,
        creator="Gerald Paddock",
        last_by="Gerald Paddock",
        created="2027-03-11T13:05:44Z",
        modified="2027-08-22T15:19:08Z",
        title="WBMPA 69 kV Subtransmission Network Bus and Impedance Register",
        excel=True,
        company=ORG,
    )

    # 9. subtransmission_breaker_outages_2027.csv (2 H2 2027 69 kV outages + authentic H1/12.47 kV switching history)
    outage_rows = [
        # Pre-H2 historical 69 kV switching
        ("OUT-2027-014", "BR-04", 1, 2, "69.0", "OPEN", "2027-03-19T06:00:00-05:00", "2027-03-26T17:00:00-05:00",
         "Wea Creek-Delphi spring relay testing"),
        ("OUT-2027-029", "BR-07", 2, 5, "69.0", "OPEN", "2027-05-04T07:00:00-05:00", "2027-05-11T18:00:00-05:00",
         "Delphi-Rossville pole structure replacement"),
        # Non-69kV distribution feeder switching inside H2 2027 (not a 69 kV branch opening)
        ("OUT-2027-052", "FDR-12-09", -1, -1, "12.47", "OPEN", "2027-08-12T08:00:00-05:00", "2027-08-12T15:00:00-05:00",
         "Frankfort 12.47 kV recloser bank maintenance"),
        # Exact H2 2027 69 kV maintenance outages matching core.OUTAGE_EVENTS!
        ("OUT-2027-061", "BR-01", 0, 1, "69.0", "OPEN",
         _est_dt(core.OUTAGE_EVENTS[0][1] * 24).isoformat(),
         (_est_dt(core.OUTAGE_EVENTS[0][2] * 24) - dt.timedelta(seconds=1)).isoformat(),
         "Lafayette North-Wea Creek 8-week reconductoring outage"),
        ("OUT-2027-074", "BR-06", 2, 4, "69.0", "OPEN",
         _est_dt(core.OUTAGE_EVENTS[1][1] * 24).isoformat(),
         (_est_dt(core.OUTAGE_EVENTS[1][2] * 24) - dt.timedelta(seconds=1)).isoformat(),
         "Delphi Industrial-Wildcat Creek 3-week insulator replacement"),
        ("OUT-2027-083", "CAP-12-03", -1, -1, "12.47", "OPEN", "2027-12-09T09:00:00-05:00", "2027-12-09T14:00:00-05:00",
         "Wea Creek 12.47 kV switched capacitor inspection"),
    ]
    with open(os.path.join(tdir, "subtransmission_breaker_outages_2027.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "outage_ticket_id", "asset_id", "from_bus_idx", "to_bus_idx", "voltage_kv",
            "breaker_state", "outage_start_est", "outage_end_est", "work_description",
        ])
        w.writerows(outage_rows)

    # 10. scada_69kv_tie_monitors_2027.csv (2 monitored branches BR-02 & BR-05 only; ~8,628 rows)
    mon_meta = [
        (0, BRANCH_IDS[core.MONITORED_BRANCHES[0]], core.NETWORK_BRANCHES[core.MONITORED_BRANCHES[0]][0],
         core.NETWORK_BRANCHES[core.MONITORED_BRANCHES[0]][1]),
        (1, BRANCH_IDS[core.MONITORED_BRANCHES[1]], core.NETWORK_BRANCHES[core.MONITORED_BRANCHES[1]][0],
         core.NETWORK_BRANCHES[core.MONITORED_BRANCHES[1]][1]),
    ]
    with open(os.path.join(tdir, "scada_69kv_tie_monitors_2027.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "operating_ts_local", "branch_id", "from_bus_name", "to_bus_name",
            "flow_p_from_mw", "flow_q_from_mvar", "receiving_bus_kv",
        ])
        for h_i in range(core.N_H2_HOURS):
            if not scada_mask[h_i]:
                continue
            ts_loc = _local_iso(core.H2_2027_H0 + h_i)
            for col_i, br_id, fi, ti in mon_meta:
                w.writerow([
                    ts_loc, br_id, core.BUS_NAMES[fi], core.BUS_NAMES[ti],
                    "%.5f" % float(world["mon_p"][h_i, col_i]),
                    "%.5f" % float(world["mon_q"][h_i, col_i]),
                    "%.4f" % float(world["mon_v"][h_i, col_i]),
                ])

    # 11. Three authentic out-of-scope utility engineering reference files (TSV, JSON, XLSX — zero CSV distractors!)
    # 11a. wbmpa_pole_attachment_joint_use_2027.tsv (637 organic pole-attachment records)
    pole_counties = ["Tippecanoe", "Carroll", "Clinton"]
    attachers = ["Tipmont Fiber LLC", "Hoosier Broadband Co-op", "AT&T Indiana", "Comcast Wabash Valley", "Metronet IN"]
    pole_ids = _non_step_ids(rng, "WBP", 637, start=30411, step_lo=3, step_hi=19)
    with open(os.path.join(tdir, "wbmpa_pole_attachment_joint_use_2027.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "pole_tag", "county", "attaching_carrier", "attachment_height_ft",
            "annual_rental_usd", "inspection_date", "nesc_clearance_status",
        ])
        for pid in pole_ids:
            insp_d = dt.date(2027, 1, 10) + dt.timedelta(days=int(rng.integers(0, 345)))
            w.writerow([
                pid,
                pole_counties[int(rng.integers(0, len(pole_counties)))],
                attachers[int(rng.integers(0, len(attachers)))],
                "%.1f" % float(rng.uniform(18.5, 26.5)),
                "%.2f" % float(rng.choice([14.85, 16.40, 18.25])),
                insp_d.isoformat(),
                "PASS" if rng.random() < 0.94 else "REMEDIATION_QUEUED",
            ])

    # 11b. miso_zone6_ancillary_regulation_clearing_2027.json (daily H2 2027 MISO Zone 6 ancillary MCPs)
    anc_records = []
    for d_off in range(core.N_H2_DAYS):
        dd = H2_START_DATE + dt.timedelta(days=d_off)
        anc_records.append({
            "operating_date": dd.isoformat(),
            "lrz": "LRZ6",
            "reg_mcp_usd_mw": round(float(max(4.5, rng.lognormal(2.35, 0.34))), 2),
            "spin_mcp_usd_mw": round(float(max(1.8, rng.lognormal(1.55, 0.38))), 2),
            "supp_mcp_usd_mw": round(float(max(0.8, rng.lognormal(0.75, 0.35))), 2),
            "mileage_ratio": round(float(rng.uniform(0.18, 0.44)), 3),
        })
    with open(os.path.join(tdir, "miso_zone6_ancillary_regulation_clearing_2027.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({
            "market": "MISO Day-Ahead Ancillary Services",
            "reserve_zone": "LRZ6",
            "published_date": "2028-01-24",
            "daily_clearing_prices": anc_records,
        }, fh, indent=2)

    # 11c. wbmpa_substation_oil_dga_lab_tests_2027.xlsx (dissolved-gas analysis lab tests for power transformers)
    wb_dga = Workbook()
    ws_dga = wb_dga.active
    ws_dga.title = "Transformer_DGA_Samples"
    ws_dga.append([
        "sample_lab_id", "substation_bus", "transformer_unit", "sample_date",
        "h2_ppm", "ch4_ppm", "c2h2_ppm", "c2h4_ppm", "co_ppm", "tdcg_ppm", "ieee_c57_condition",
    ])
    tx_units = [
        ("Lafayette_North_138_69", "T1-138/69-250MVA"),
        ("Lafayette_North_138_69", "T2-138/69-250MVA"),
        ("Lafayette_North_138_69", "T3-138/69-250MVA"),
        ("Wea_Creek_69", "T1-69/12.47-90MVA"),
        ("Wea_Creek_69", "T2-69/12.47-90MVA"),
        ("Delphi_Industrial_69", "T1-69/12.47-110MVA"),
        ("Delphi_Industrial_69", "T2-69/12.47-110MVA"),
        ("Frankfort_East_69", "T1-69/12.47-85MVA"),
        ("Rossville_Ag_69", "T1-69/12.47-60MVA"),
    ]
    lab_seq = 9104
    sample_dates = ["2027-02-14", "2027-05-19", "2027-08-24", "2027-11-17", "2028-01-12"]
    dga_cache = {}
    for sd in sample_dates:
        for bname, tname in tx_units:
            if rng.random() < 0.08:
                continue
            lab_seq += int(rng.integers(3, 19))
            h2 = round(float(rng.uniform(14.0, 68.0)), 1)
            ch4 = round(float(rng.uniform(8.0, 42.0)), 1)
            c2h2 = round(float(rng.uniform(0.0, 1.4)), 1)
            c2h4 = round(float(rng.uniform(4.0, 26.0)), 1)
            co = round(float(rng.uniform(110.0, 340.0)), 1)
            r_no = ws_dga.max_row + 1
            ws_dga.append([
                "DGA-IN-%05d" % lab_seq, bname, tname, sd,
                h2, ch4, c2h2, c2h4, co,
                "=SUM(E%d:I%d)" % (r_no, r_no),
                "Condition 1 - Normal",
            ])
            dga_cache["J%d" % r_no] = round(h2 + ch4 + c2h2 + c2h4 + co, 1)
    _style_wb_sheet(
        ws_dga,
        {"A": 15, "B": 25, "C": 21, "D": 13, "E": 10, "F": 10, "G": 10, "H": 10, "I": 10, "J": 12, "K": 22},
        num_fmts={5: "0.0", 6: "0.0", 7: "0.0", 8: "0.0", 9: "0.0", 10: "0.0"},
    )
    dga_xlsx_path = os.path.join(tdir, "wbmpa_substation_oil_dga_lab_tests_2027.xlsx")
    wb_dga.save(dga_xlsx_path)
    _cache_xlsx_values(dga_xlsx_path, {1: dga_cache})
    postprocess.normalize_ooxml(
        dga_xlsx_path,
        creator="Gerald Paddock",
        last_by="Gerald Paddock",
        created="2027-02-20T16:12:08Z",
        modified="2028-01-16T18:04:22Z",
        title="WBMPA Substation Power Transformer Dissolved Gas Analysis Log",
        excel=True,
        company=ORG,
    )

    # Distinct per-file weekday timestamps (every export strictly <= 2028-04-21 after MISO BPM-005 S105 closeout!)
    export_times = {
        "wbmpa_metering_operations_memo.txt": dt.datetime(2028, 4, 21, 14, 15, 22, tzinfo=dt.timezone.utc),
        "miso_wholesale_settlements_2027.csv": dt.datetime(2028, 4, 18, 16, 48, 10, tzinfo=dt.timezone.utc),
        "cis_standard_billing_2026_2028.csv": dt.datetime(2028, 2, 3, 21, 14, 44, tzinfo=dt.timezone.utc),
        "ami_class_interval_reads_2026_2028.ndjson": dt.datetime(2028, 2, 3, 19, 32, 18, tzinfo=dt.timezone.utc),
        "der_billing_ledger_2026_2028.csv": dt.datetime(2028, 2, 1, 17, 25, 36, tzinfo=dt.timezone.utc),
        "der_interconnection_permits.tsv": dt.datetime(2028, 1, 28, 15, 11, 52, tzinfo=dt.timezone.utc),
        "der_account_transfers_and_modifications.tsv": dt.datetime(2028, 1, 31, 18, 40, 14, tzinfo=dt.timezone.utc),
        "nem_credit_bank_journal_2027.csv": dt.datetime(2028, 2, 1, 18, 9, 4, tzinfo=dt.timezone.utc),
        "miso_node_lmp_monthly_2027.xml": dt.datetime(2028, 4, 18, 17, 3, 28, tzinfo=dt.timezone.utc),
        "der_inverter_telemetry_log_2027.ndjson": dt.datetime(2028, 2, 1, 20, 51, 16, tzinfo=dt.timezone.utc),
        "substation_69kv_bus_loads_2027.csv": dt.datetime(2028, 1, 31, 22, 17, 40, tzinfo=dt.timezone.utc),
        "wheeling_interchange_2027.csv": dt.datetime(2028, 1, 31, 22, 24, 58, tzinfo=dt.timezone.utc),
        "subtransmission_breaker_outages_2027.csv": dt.datetime(2028, 1, 28, 14, 33, 6, tzinfo=dt.timezone.utc),
        "scada_69kv_tie_monitors_2027.csv": dt.datetime(2028, 1, 31, 22, 31, 12, tzinfo=dt.timezone.utc),
        "wbmpa_pole_attachment_joint_use_2027.tsv": dt.datetime(2028, 1, 21, 19, 44, 30, tzinfo=dt.timezone.utc),
        "miso_zone6_ancillary_regulation_clearing_2027.json": dt.datetime(2028, 1, 24, 15, 28, 46, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(tdir, export_times)
    postprocess.zip_folder(tdir, os.path.join(out_dir, "target.zip"), zone="America/Indiana/Indianapolis")
    return world, {
        "file_count": len(os.listdir(tdir)),
        "miso_rows": len(miso_rows),
        "cis_rows": len(cis_rows),
        "der_id_map": der_id_map,
    }


if __name__ == "__main__":
    task_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    _, info = build_pack(task_root)
    print("Built target/ (%d files, MISO=%d rows, CIS=%d rows)" % (
        info["file_count"], info["miso_rows"], info["cis_rows"]))
