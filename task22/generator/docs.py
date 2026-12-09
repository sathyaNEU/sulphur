"""Generate the two governing PDF documents for task22 v5 via officepdf.build (LibreOffice Writer 24.2)."""
import os
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

import officepdf
import world


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#3A4A5E")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.5, leading=13, textColor=slate, spaceAfter=10),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=navy, spaceBefore=10, spaceAfter=4),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.5, leading=13.5, spaceAfter=5),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=9.3, leading=13, leftIndent=14, spaceAfter=3.5),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.5, leading=11.5, textColor=slate, spaceBefore=6),
    )


def build_schedule_dh7_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("MORAVSKE TEPLARENSKE SITE A.S.", st["sub"]),
        Paragraph("Schedule DH-7: 2027 Thermal Modernization Allocation Standard", st["title"]),
        Paragraph(
            "Document Ref: MTS-REG-DH7-2027  |  Effective Date: 18 November 2026  |  "
            "Issued by: Network Planning Directorate (" + world.PEOPLE["planning"] + ")",
            st["sub"],
        ),
        Paragraph("1. Purpose and Regulatory Scope", st["h1"]),
        Paragraph(
            "Schedule DH-7 governs the allocation of Moravske Teplarenske Site a.s. (MTS) capital modernization "
            "slots across the utility's physically independent secondary hot-water distribution loops for the 2027 "
            "tariff year. All thermal and hydraulic loss calculations apply exclusively to active secondary "
            "distribution networks between loop exchange headers and active customer building substations.",
            st["body"],
        ),
        Paragraph(
            "Out-of-scope activities are excluded from Schedule DH-7 loop burden accounting: upstream combined "
            "heat and power (CHP) boiler fuel procurement and biomass co-firing mixes, retail customer billing "
            "receivables and arrears aging, and administrative or service vehicle fleet operations.",
            st["body"],
        ),
        Paragraph("2. Distribution Energy Burden Identity and Allocation Rule", st["h1"]),
        Paragraph(
            "For each secondary distribution loop i, the projected 2027 annual distribution energy burden per "
            "route kilometer (expressed in thousand CZK per kilometer-year) is defined as:",
            st["body"],
        ),
        Paragraph(
            "<b>B_i = [ p_heat_i * (Q_cond_2027_i + Q_bypass_2027_i) + p_elec_i * E_pump_2027_i ] / (1,000 * L_km_i)</b>",
            st["bul"],
        ),
        Paragraph(
            "where p_heat_i is the loop's filed 2027 wholesale heat cost in CZK per GJ, p_elec_i is the filed "
            "2027 auxiliary circulation electricity tariff in CZK per MWh, and L_km_i is total active trunk route "
            "length in kilometers as carried in the 2027 tariff schedule.",
            st["body"],
        ),
        Paragraph(
            "Loops are ranked in descending order of projected 2027 distribution energy burden B_i against the "
            "Schedule DH-7 modernization efficiency screen of <b>1,710.0 thousand CZK per route kilometer-year</b> "
            "(inclusive). The top three loops clearing the 1,710.0 screen receive 2027 thermal modernization "
            "capital slots. The fourth-ranked loop clearing the screen is designated official runner-up for "
            "contingent release should an awarded loop experience permitting delay. Loops below 1,710.0 are "
            "deferred to the 2028 filing cycle.",
            st["body"],
        ),
        Paragraph("3. Definitions of the Three Annual Distribution Loss Components", st["h1"]),
        Paragraph(
            "<b>3.1 Trunk Conductive Heat Loss (GJ/yr):</b> Total annual thermal energy dissipated through "
            "buried trunk pipe insulation across all active loop branches over a standard 52-week year, "
            "evaluated under normal Moravian regional climate conditions defined by the 30-year Czech "
            "Hydrometeorological Institute (CHMI) archive spanning 1997 through 2026 (equal-year average across "
            "all 30 years for each loop's river basin).",
            st["bul"],
        ),
        Paragraph(
            "<b>3.2 Low-Temperature Hydraulic Pumping Electricity (MWh/yr):</b> Total annual electrical energy "
            "drawn by secondary loop circulation pumps across all 730 twelve-hour half-day operating intervals "
            "of 2027 when operating under the filed 2027 low-temperature supply schedule and projected 2027 "
            "half-day thermal loads.",
            st["bul"],
        ),
        Paragraph(
            "<b>3.3 Substation Primary Control-Valve Bypass Thermal Loss (GJ/yr):</b> Total annual thermal "
            "energy lost through primary control valves operating in a bypassing state across all active "
            "building substations on the loop over the 365 days of 2027, weighted by the filed 365-day seasonal "
            "thermal schedule and each loop's filed bypass thermal intensity per connected MW.",
            st["bul"],
        ),
        Paragraph("4. Valve Fleet Replacement Mandate (July 2025 Cutover)", st["h1"]),
        Paragraph(
            "Under MTS Technical Directive TD-2025-14, effective 12:00 CET on 1 July 2025, every legacy brass-seat "
            "primary control valve (GEN1_BRASS) serviced during any substation visit is permanently replaced "
            "with a ceramic-cartridge primary control valve (GEN2_CERAMIC). Ceramic units remain in service on "
            "subsequent visits. Projections for 2027 must reflect active substation valve configurations as of "
            "31 December 2026 and continued conversion of remaining GEN1_BRASS units serviced during 2027.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("5. Summary of Governance Parameters", st["h1"]),
            Table(
                [
                    ["Parameter", "Schedule DH-7 Specification"],
                    ["Capital Modernization Slots", "Top 3 loops clearing screen; #4 designated runner-up"],
                    ["Efficiency Screen (Inclusive)", "1,710.0 thousand CZK per route km-year"],
                    ["Hydrological Normal Reference", "30-year CHMI Moravian archive (1997-2026, equal-year mean)"],
                    ["2027 Hydraulic Evaluation Grid", "730 half-day periods (12 hours each, 365 days)"],
                    ["Ceramic Valve Replacement Cutover", "1 July 2025, 12:00 CET (all serviced GEN1_BRASS -> GEN2_CERAMIC)"],
                    ["Currency and Energy Units", "CZK (thousands/km-yr), thermal GJ, electrical MWh"],
                ],
                colWidths=[175, 290],
            ),
        ]),
        Paragraph("6. Filing Governance, Audit Retention, and Sign-Off", st["h1"]),
        Paragraph(
            "All conformed loop-level schedules and supporting workbooks prepared under Schedule DH-7 are archived "
            "for seven tariff years in the MTS Regulatory Repository for inspection by the Energy Regulatory Office "
            "(ERU). Calculations must tie historical 2021-2026 baselines to Financial Control annual operating "
            "summaries prior to submitting 2027 modernization allocations to the Board of Directors.",
            st["body"],
        ),
        Paragraph(
            "Capital commitments for awarded loops are released in Q1 2027 following municipal excavation permitting "
            "and contractor framework sign-off. Where an awarded loop incurs a permitting deferral exceeding 120 "
            "calendar days, the designated fourth-ranked runner-up automatically receives the released capital slot "
            "under identical Schedule DH-7 terms.",
            st["body"],
        ),
        Paragraph(
            "Approved for 2027 regulatory submission by " + world.PEOPLE["planning"] + ", Director of Network Planning, "
            "and countersigned by " + world.PEOPLE["finance"] + ", Regulatory Tariff Controller.",
            st["small"],
        ),
    ]
    fname = "schedule_dh7_capital_standard.pdf"
    author, created, modified = world.FILE_STAMPS[fname]
    officepdf.build(
        os.path.join(out_dir, fname),
        story,
        title="Schedule DH-7: 2027 Thermal Modernization Allocation Standard",
        author=author,
        subject="2027 District Heating Thermal Modernization Governance Standard",
        header="Moravske Teplarenske Site a.s.  |  MTS-REG-DH7-2027",
        footer="Schedule DH-7 Capital Allocation Standard (2027 Tariff Year)",
        created=created,
        modified=modified,
        producer="LibreOffice 24.2",
    )


def build_protocol_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("MORAVSKE TEPLARENSKE SITE A.S.", st["sub"]),
        Paragraph("Operational Telemetry, Hydraulic Dispatch, and Valve Maintenance Protocol", st["title"]),
        Paragraph(
            "Document Ref: MTS-OPS-410 Rev. 4  |  Effective Date: 24 November 2026  |  "
            "Issued by: Dispatch & Metering Operations (" + world.PEOPLE["operations"] + ")",
            st["sub"],
        ),
        Paragraph("1. System Scope, Metering Standards, and Operational Timekeeping", st["h1"]),
        Paragraph(
            "This protocol establishes field metering conventions, SCADA polling and safety thresholds, enterprise "
            "data migration codes, and substation service dispatch practices across MTS secondary hot-water "
            "distribution loops. Heat meters installed at loop exchange headers and monitored trunk chambers conform "
            "to EN 1434 Class 2 accuracy tolerances and undergo statutory verification every four years. All telemetry "
            "historians, SCADA archives, and maintenance logs operate on Central European Time (Europe/Prague). "
            "Extracts prepared for the 2027 regulatory cycle close at 31 December 2026.",
            st["body"],
        ),
        Paragraph("2. Enterprise Resource Planning (ERP) Code Migration and Record Quality", st["h1"]),
        Paragraph(
            "On 1 January 2023, MTS migrated from its regional legacy loop identifiers (JM-01 through JM-08 and "
            "corresponding legacy trunk branch codes) to canonical Moravian loop names and three-letter branch "
            "prefixes. Pre-2023 records retain legacy loop identifiers across telemetry and maintenance logs; "
            "pre-2023 SCADA hydraulic half-day exports additionally retain Czech dot-separated calendar dates "
            "(DD.MM.YYYY), whereas post-migration exports use ISO dates (YYYY-MM-DD). A mapping table links every "
            "legacy loop and branch identifier to its canonical asset name.",
            st["body"],
        ),
        Paragraph(
            "Telemetry gateways occasionally re-transmit identical record packets during network failovers, "
            "producing exact duplicate entries with the same unique record identifier. In addition, commissioning "
            "flushes on trunk branches, SCADA transmitter calibration checks, cancelled substation dispatches, "
            "and decommissioned building substations are retained in raw exports with explicit status markers "
            "so audit trails remain intact; only active operating records enter annual operating summaries.",
            st["body"],
        ),
        Paragraph("3. Underground Trunk-Pipe Thermal Metering", st["h1"]),
        Paragraph(
            "Each secondary loop is divided into monitored buried trunk branches grouped by corridor soil and "
            "conduit environment: alluvial concrete ducts, direct-buried alluvial lines, sandy loam trenches, "
            "and dry limestone bedrock. Weekly branch conductive dissipation (in gigajoules per week) reflects "
            "branch length in kilometers, effective thermal transmittance in W/(m-K), the weekly mean pipe-water "
            "to surrounding soil temperature differential in degrees Celsius, and the exact SI weekly conversion "
            "factor of 0.6048 GJ per (km * W/m-K * C * week). Trunk chamber isolation valves are inspected annually "
            "for groundwater ingress during spring thaw.",
            st["body"],
        ),
        Paragraph(
            "Regional meteorological and hydrological inputs (weekly air temperature, reference soil temperature, "
            "precipitation in mm, and potential evapotranspiration in mm) are compiled by river basin from CHMI "
            "Moravian observation stations covering 1997 through 2026.",
            st["body"],
        ),
        Paragraph("4. Secondary Loop Hydraulic SCADA, Pressure Limits, and Header Operations", st["h1"]),
        Paragraph(
            "Loop circulation headers poll field transmitters at five-minute intervals and roll up 12-hour half-day "
            "operating summaries (AM covering 06:00-18:00 and PM covering 18:00-06:00) recording outdoor air "
            "temperature, delivered thermal power in MW, supply and return water temperatures in degrees Celsius, "
            "mass circulation flow in tonnes per hour, and circulation pump electrical draw in MWh. Mass flow "
            "satisfies the standard hot-water energy balance using water specific heat factor 3,600 / 4.186 = "
            "860.01 tonnes per hour per (MW / C). Maximum continuous header differential pressure is capped at "
            "1.6 MPa across all secondary loops, with variable-frequency drives tripping to safe recirculation "
            "on sudden pressure loss.",
            st["body"],
        ),
        Paragraph(
            "During historical winter boiler or CHP unit output restrictions, header supply temperatures temporarily "
            "operated below standard outdoor-reset curves; SCADA tags those shift intervals with an upstream plant "
            "restriction indicator for dispatch review. Substation heat-exchange equipment inventory (comprising "
            "modern plate heat exchangers and older building radiator connections) is tracked separately in the "
            "annual loop asset and tariff schedule.",
            st["body"],
        ),
        Paragraph("5. Building Substation Control-Valve Maintenance Operations", st["h1"]),
        Paragraph(
            "MTS field technicians service substation primary control valves under two overlapping operational "
            "streams: recurring scheduled preventive maintenance inspections and unscheduled reactive dispatches "
            "prompted by building operator temperature or differential-pressure complaints. Standard lock-out and "
            "thermal-isolation checklists require depressurizing the substation primary manifold below 0.3 MPa before "
            "actuator removal. Service tickets log the substation identifier, visit timestamp, prior visit timestamp, "
            "valve series found on arrival, whether the valve was found bypassing, and valve series left in service.",
            st["body"],
        ),
        Paragraph(
            "Dispatch records do not separately code whether a bypassing valve was discovered during routine "
            "preventive maintenance or via an unscheduled building complaint. Since 12:00 CET on 1 July 2025, "
            "every serviced GEN1_BRASS valve has been replaced with a GEN2_CERAMIC cartridge regardless of "
            "whether it was found healthy or bypassing. Active substation end-of-year snapshots record current "
            "connected load, valve series in place at 31 December 2026, and timestamp of the most recent visit.",
            st["body"],
        ),
        Paragraph(
            "Issued by " + world.PEOPLE["operations"] + ", Head of Dispatch & Metering Operations. "
            "Annual operating volumes reconcile to MTS Financial Control summaries prepared by " + world.PEOPLE["finance"] + ".",
            st["small"],
        ),
    ]
    fname = "mts_telemetry_and_dispatch_protocol.pdf"
    author, created, modified = world.FILE_STAMPS[fname]
    officepdf.build(
        os.path.join(out_dir, fname),
        story,
        title="MTS Operational Telemetry, Hydraulic Dispatch, and Valve Maintenance Protocol",
        author=author,
        subject="Operational Field Metering and Maintenance Record Conventions",
        header="Moravske Teplarenske Site a.s.  |  MTS-OPS-410 Rev. 4",
        footer="Dispatch & Metering Operations Protocol",
        created=created,
        modified=modified,
        producer="LibreOffice 24.2",
    )


def generate_docs(out_dir):
    build_schedule_dh7_pdf(out_dir)
    build_protocol_pdf(out_dir)
