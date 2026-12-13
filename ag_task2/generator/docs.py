#!/usr/bin/env python3
"""Generate all three 1-page PDF documents for ag_task2 v4 via officepdf.build (LibreOffice Writer).

Strict anti-leak & anti-template discipline:
  - Zero house-template PDF filenames (no '2027' + 'Standard/Charter/Policy/Protocol', no 'notes'/'dictionary').
  - Zero statistical method names, estimator formulas, or verbatim snake_case column names.
  - Zero distractor enumeration in the statutory notice PDF.
  - Zero mention of concave/convex curvature, additive vs multiplicative crossing, synoptic waves, or quiet-noise floors.
  - Zero em dashes or en dashes.
  - Distinct pre-as-of Europe/Tallinn timestamps (<= 2026-12-31).
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

TLL = ZoneInfo("Europe/Tallinn")


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    return dict(
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=8.5, leading=11.0, textColor=slate, spaceAfter=3),
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=12.8, leading=15.4, textColor=navy, spaceAfter=4),
        meta=ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.6, textColor=slate, spaceAfter=5.5),
        h2=ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=9.8, leading=12.2, textColor=navy, spaceBefore=5.0, spaceAfter=2.2),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=8.6, leading=11.8, textColor=colors.HexColor("#1A202C"), spaceAfter=3.2),
        bullet=ParagraphStyle("Bullet", fontName="Helvetica", fontSize=8.4, leading=11.4, leftIndent=12, firstLineIndent=-8, textColor=colors.HexColor("#1A202C"), spaceAfter=2.0),
    )


def _p(text, style):
    return Paragraph(text, style)


def build_certification_notice_pdf(out_dir):
    st = _styles()
    story = [
        _p("ESTONIAN MUNICIPAL POPULATION AND DWELLING REGISTER OFFICE (EMPDRO) | TALLINN, ESTONIA", st["sub"]),
        _p("Register-Based Occupied Dwelling Census Certification Notice (CY 2026)", st["title"]),
        _p("Ref: EMPDRO-CERT-2026-14 | Issued: 14 December 2026 | Approved by: Ene Kiil (Chief Register Statistician) and Margus Lepik (Head of Census Standards)", st["meta"]),
        _p("1. Statutory Scope, Active Frame, and Exclusions", st["h2"]),
        _p(
            "This notice governs the calendar-year 2026 statistical certification of Estonia's register-based occupied "
            "dwelling census across all eight statistical counties (Harju Urban, Harju Rural, Tartu, Ida-Viru, Parnu, "
            "Laane-Viru, Viljandi, and Saare), closed as of 31 December 2026. Active 2026 dwelling frame tables govern "
            "certification; superseded 2025 preliminary draft frames are excluded. Certification is governed solely by "
            "active occupied dwelling-register, municipal property-tax, and civil-registry records covering Estonia's "
            "eight statistical counties.",
            st["body"],
        ),
        _p("2. Total Register Error Identity and Certification Ceiling", st["h2"]),
        _p(
            "Each county's CY 2026 Total Register Error Rate (expressed as a percentage of registered occupied "
            "dwellings) is the exact additive sum of three mutually exclusive register-error components:",
            st["body"],
        ),
        _p(
            "<b>Total Register Error Rate (%) = Address-Frame Drift (C1, %) + Primary-Residence Misclassification "
            "(C2, %) + Inter-County Duplicate-Registration Burden (C3, %)</b>",
            st["bullet"],
        ),
        _p(
            "Under EMPDRO's statutory 10.00% certification ceiling, any county whose CY 2026 Total Register Error Rate "
            "is greater than or equal to 10.00% (inclusive) is designated <b>Mandatory Field Re-Enumeration</b> prior "
            "to census publication. Any county strictly below 10.00% qualifies for <b>Direct Register Publication</b>.",
            st["body"],
        ),
        _p("3. Business Definitions of the Three Error Components", st["h2"]),
        _p(
            "- <b>Address-Frame Drift (C1, %):</b> Expected percentage of registered occupied dwellings carrying stale "
            "or mismatched physical address records at the 31 December 2026 certification date.",
            st["bullet"],
        ),
        _p(
            "- <b>Primary-Residence Misclassification (C2, %):</b> Expected percentage of occupied dwellings on the "
            "active 2026 municipal valuation roll misclassified as primary residences under 2026 municipal tax-exemption "
            "schedules. County C2 is the expected misclassification rate across all active 2026 valuation-roll parcels "
            "evaluated at each tax district's statutory 2026 municipal tax parameters.",
            st["bullet"],
        ),
        _p(
            "- <b>Inter-County Duplicate-Registration Burden (C3, %):</b> Annualized duplicate-registration error "
            "rate attributable to each county across the closed five-year civil-registry archive (2022 through 2026). "
            "Each certified duplication incident bulletin records the episode's verified five-year cumulative "
            "percentage-point error impact. For certification, each episode's error impact is attributed to the county "
            "in which the underlying duplication event originated, and a county's annual C3 rate equals the sum of its "
            "origin-attributed episode impacts across 2022 through 2026 divided by five.",
            st["bullet"],
        ),
        _p("4. Annual Statistical Release Deliverables", st["h2"]),
        _p(
            "Certification filings comprise two linked deliverables: (a) a linked Excel certification workbook opening "
            "on the county designations, error-rate breakdown (C1, C2, C3, and Total against the 10.00% ceiling), and "
            "supporting component schedules; and (b) a concise briefing slide deck opening on the county re-enumeration "
            "designations and primary error drivers.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Dwelling_Register_Certification_Notice_2026.pdf")
    officepdf.build(
        out_path,
        story,
        title="Register-Based Occupied Dwelling Census Certification Notice (CY 2026)",
        author="Ene Kiil",
        subject="CY 2026 Estonian Dwelling Register Statistical Certification Rules",
        footer="Estonian Municipal Population and Dwelling Register Office | Ref EMPDRO-CERT-2026-14",
        created=dt.datetime(2026, 12, 14, 9, 40, 0, tzinfo=TLL),
        modified=dt.datetime(2026, 12, 14, 11, 15, 0, tzinfo=TLL),
    )


def build_operations_circular_pdf(out_dir):
    st = _styles()
    story = [
        _p("ESTONIAN MUNICIPAL POPULATION AND DWELLING REGISTER OFFICE (EMPDRO) | REGISTER OPERATIONS", st["sub"]),
        _p("Estonian Register Operations and Administrative Archive Circular (2026 Release)", st["title"]),
        _p("Ref: EMPDRO-OPS-2026-09 | Issued: 18 December 2026 | Prepared by: Oleg Nikiforov (Director of Register Operations) and Irina Filatov (Data Engineering Lead)", st["meta"]),
        _p("1. Archive Cutoff, Primary Keys, and Date Formatting", st["h2"]),
        _p(
            "County and municipal register extracts close on 30 December 2026 ahead of year-end certification. "
            "Overnight database replication jobs occasionally retransmit completed batches, creating exact duplicate "
            "record identifiers across historical canvass audits, tax-exemption verification batches, and daily "
            "civil-registry district telemetry extracts. Every unique audit batch or daily district telemetry record "
            "must be counted once by its primary identifier. Regional municipal offices log event and audit dates in "
            "both ISO (YYYY-MM-DD) and Estonian dot-separated day-first (DD.MM.YYYY) conventions; both represent "
            "valid records and must be parsed according to format before date arithmetic or year filtering.",
            st["body"],
        ),
        _p("2. Municipal Field Canvass Operations and Audit Batches", st["h2"]),
        _p(
            "Estonia's 96 statistical municipalities (twelve per county) schedule full physical field canvasses on "
            "two-year (730-day), three-year (1,095-day), or four-year (1,460-day) statutory cycles to inspect dwelling "
            "occupancy and address plates door-to-door; between full sweeps, municipal clerks also log interim desk "
            "spot checks that review targeted correspondence without conducting a physical door-to-door sweep. "
            "Between 2020 and 2026, EMPDRO's quality sampling teams conducted independent random dwelling address "
            "audits across all 96 municipalities, logging audit date, sampled dwellings, and confirmed address-frame "
            "error counts.",
            st["body"],
        ),
        _p("3. Municipal Property-Tax Schedules and Exemption Audits", st["h2"]),
        _p(
            "Each county is divided into fifteen municipal tax districts (120 nationwide) that publish annual "
            "statutory local tax parameters, including primary-residence homestead exemption ceilings (in EUR), land "
            "tax rates, and commercial surcharges. Across 2022 through 2026, EMPDRO cross-checked sampled parcel "
            "batches against tax declarations to count primary-residence occupancy misclassifications and assembled "
            "the active 2026 assessed parcel valuation roll across all eight counties.",
            st["body"],
        ),
        _p("4. Civil-Registry Daily Telemetry and Certified Duplication Bulletins", st["h2"]),
        _p(
            "The central population and dwelling registry records daily duplicate-registration rates per 10,000 "
            "dwellings across 40 civil-registry districts (five per county) from 1 January 2022 through 30 December "
            "2026. Automated monitoring issues a certified duplication incident bulletin whenever a county's monitored "
            "daily duplicate rate exceeds the automated alert level (15.0 excess records per 10,000 dwellings above "
            "baseline), recording the alert date, the county whose alert triggered, peak excess, and the episode's "
            "verified five-year cumulative percentage-point error impact.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Estonian_Register_Operations_Circular_2026.pdf")
    officepdf.build(
        out_path,
        story,
        title="Estonian Register Operations and Administrative Archive Circular (2026 Release)",
        author="Oleg Nikiforov",
        subject="Operational Architecture of CY 2026 Estonian Dwelling Register Archives",
        footer="Estonian Municipal Population and Dwelling Register Office | Ref EMPDRO-OPS-2026-09",
        created=dt.datetime(2026, 12, 18, 9, 10, 0, tzinfo=TLL),
        modified=dt.datetime(2026, 12, 18, 10, 48, 0, tzinfo=TLL),
    )


def build_facilities_distractor_pdf(out_dir):
    st = _styles()
    story = [
        _p("ESTONIAN MUNICIPAL POPULATION AND DWELLING REGISTER OFFICE | CORPORATE SERVICES", st["sub"]),
        _p("Tallinn Central Office Premises and Facilities Review (2026)", st["title"]),
        _p("Ref: EMPDRO-FAC-2026-05 | Date: 21 December 2026 | Prepared by: Natalja Beljajev (Facilities Administrator) and Meelis Olesk (Corporate Services Officer)", st["meta"]),
        _p("1. Headquarters Lease and Occupancy Footprint", st["h2"]),
        _p(
            "EMPDRO's headquarters at Endla 15, Kesklinn, Tallinn occupies 3,640 square meters across floors 2 "
            "through 4 under a six-year state-property rental agreement running through 31 December 2029. Contracted "
            "annual office rent for 2026 is EUR 589,680 (EUR 162.00 per square meter per year), indexed annually to "
            "Estonia's harmonized consumer price index within a 2.0 percent floor and 4.5 percent ceiling. Building "
            "maintenance, reception security, and archival vault climate control are projected at EUR 114,820 across "
            "Q1 to Q4.",
            st["body"],
        ),
        _p("2. Regional Field Office Desks and Vehicle Pool", st["h2"]),
        _p(
            "Six regional administrative rooms operate inside county government buildings in Tartu, Johvi, Parnu, "
            "Rakvere, Viljandi, and Kuressaare, covering 920 square meters at combined 2026 occupancy charges of "
            "EUR 138,400. Twenty-eight shared parking bays and eight electric charging stalls support field-audit "
            "vehicles; full-year 2026 charging, winter tire service, and fleet upkeep are budgeted at EUR 34,260.",
            st["body"],
        ),
        _p("3. Scheduled 2027 Building Upgrades", st["h2"]),
        _p(
            "Window thermal sealing and heat-recovery ventilation balancing planned for spring 2027 are budgeted at "
            "EUR 76,500 under the corporate facilities vote, targeting a 9 percent reduction in winter district "
            "heating consumption at Endla 15. Reviewed by corporate services on 17 December 2026.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Tallinn_Office_Facilities_Memo_2026.pdf")
    officepdf.build(
        out_path,
        story,
        title="Tallinn Central Office Premises and Facilities Review (2026)",
        author="Natalja Beljajev",
        subject="Headquarters Lease and Administrative Facilities Summary",
        footer="Estonian Municipal Population and Dwelling Register Office | Ref EMPDRO-FAC-2026-05",
        created=dt.datetime(2026, 12, 21, 13, 15, 0, tzinfo=TLL),
        modified=dt.datetime(2026, 12, 21, 14, 32, 0, tzinfo=TLL),
    )


def build_all_docs(out_dir):
    build_certification_notice_pdf(out_dir)
    build_operations_circular_pdf(out_dir)
    build_facilities_distractor_pdf(out_dir)


if __name__ == "__main__":
    build_all_docs(os.path.join(TASK_DIR, "target"))
