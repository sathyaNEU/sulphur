#!/usr/bin/env python3
"""Generate the single 1-page parliamentary resolution PDF for ag_task2 v5 via officepdf.build (LibreOffice Writer).

Strict anti-leak & anti-template discipline:
  - Exactly ONE governing PDF (no twin Standard + Charter pair -> 0/8 house-template tells).
  - Pure statutory scope, multiplicative formula, estimand definitions, ceiling tiers, and filing deliverables.
  - Zero statistical methods, estimator names, or mechanism hints (zero mention of channel proxy rotation,
    prior-shift EM, CATI/CAPI anchoring, pilot CV shrinkage, permit early-exit vs grace rates, or billing cutoffs).
  - Zero distractor enumeration and zero em/en dashes.
  - Pre-as-of Europe/Ljubljana timestamp (<= 2026-12-31).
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

LJU = ZoneInfo("Europe/Ljubljana")


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    ink = colors.HexColor("#1A202C")
    return dict(
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=8.4, leading=10.8, textColor=slate, spaceAfter=3),
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=12.6, leading=15.0, textColor=navy, spaceAfter=4),
        meta=ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.1, leading=10.4, textColor=slate, spaceAfter=5.5),
        h2=ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=9.6, leading=12.0, textColor=navy, spaceBefore=5.0, spaceAfter=2.2),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=8.5, leading=11.6, textColor=ink, spaceAfter=3.2),
        bullet=ParagraphStyle("Bullet", fontName="Helvetica", fontSize=8.3, leading=11.2, leftIndent=12, firstLineIndent=-8, textColor=ink, spaceAfter=2.0),
    )


def _p(text, style):
    return Paragraph(text, style)


def build_parliamentary_resolution_pdf(out_dir):
    st = _styles()
    story = [
        _p("REPUBLIC OF SLOVENIA | STATISTICAL OFFICE OF SLOVENIA (REGISTER TRANSITION DIRECTORATE) | LJUBLJANA", st["sub"]),
        _p("Parliamentary Resolution on the 2027 Municipal Housing Equalization Appropriation Filing", st["title"]),
        _p(
            "Resolution Ref: DZ-RS-2026-418 | Adopted: 14 December 2026 | Signatories: Mojca Kolar (Director, Register Transition Directorate) "
            "and Borut Zupan (Secretary, Municipal Equalization Committee)",
            st["meta"],
        ),
        _p("1. Statutory Scope, Active Cadastral Frame, and Exclusions", st["h2"]),
        _p(
            "This resolution governs the CY 2027 statutory municipal housing equalization appropriation filing for Slovenia's two Eurostat NUTS-2 "
            "cohesion treasuries: Zahodna Slovenija (SI04) and Vzhodna Slovenija (SI03). All projections are evaluated undiscounted for calendar "
            "year 2027 (1 January to 31 December 2027) using closed administrative, survey, permit, and municipal utility archives through 31 December "
            "2026. The governing dwelling stock is the certified 2027 cadastral frame filed in cadastral_dwelling_frame_2027.xlsx (420.0 thousand "
            "registered dwellings in Zahodna Slovenija and 440.0 thousand in Vzhodna Slovenija, 860.0 thousand nationally). Official statistical "
            "releases outside residential dwelling occupancy, household entitlement, and residency-permit equalization scope do not enter the filing.",
            st["body"],
        ),
        _p("2. Statutory Equalization Liability Formula and Component Definitions", st["h2"]),
        _p(
            "For each cohesion treasury r, projected CY 2027 eligible resident housing stock (in thousands of households) and projected CY 2027 "
            "statutory equalization liability (in EUR millions) follow the binding demographic-fiscal identity:",
            st["body"],
        ),
        _p(
            "- Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) - PermitLapse_r (thousands)",
            st["bullet"],
        ),
        _p(
            "- Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000",
            st["bullet"],
        ),
        _p(
            "Each treasury's four structural quantities are defined on closed calendar-year bases as follows:",
            st["body"],
        ),
        _p(
            "- PrimaryShare_r (%): CY 2026 habitual primary-residence share among registered dwellings in treasury r (100% minus the CY 2026 "
            "non-resident dwelling share), estimated on the full 2026 signs-of-life population.",
            st["bullet"],
        ),
        _p(
            "- Entitlement_r (EUR/household): Expected CY 2027 true annual statutory housing-support entitlement per eligible resident "
            "household in treasury r, expressed in EUR per household.",
            st["bullet"],
        ),
        _p(
            "- PermitLapse_r (thousands of households): Expected CY 2027 temporary-residency permit overcoverage exiting the active 31 December "
            "2026 permit register in treasury r, comprising mid-term early departures and actual unrenewed expirations while excluding renewals "
            "extended under statutory grace, weighted by each permit record's households_covered (15 households per record).",
            st["bullet"],
        ),
        _p(
            "- ActiveOcc_r (%): Full-year CY 2026 utility-verified active dwelling occupancy share (100% minus the CY 2026 dwelling vacancy rate) "
            "among registered dwellings in treasury r, measured on a complete 1 January to 31 December 2026 calendar-year basis.",
            st["bullet"],
        ),
        _p("3. Appropriation Ceiling Tiers and Archive Conformance Rules", st["h2"]),
        _p(
            "Each cohesion treasury is assigned independently to its binding 2027 parliamentary reserve ceiling tier under left-inclusive euro "
            "brackets (filed identically in statutory_appropriation_bands_2027.json): Tier I (Standard Reserve) strictly below EUR 205.0 million; "
            "Tier II (Enhanced Reserve) EUR 205.0 million to below EUR 230.0 million; Tier III (Expanded Reserve) EUR 230.0 million to below "
            "EUR 255.0 million; and Tier IV (Emergency Reserve) EUR 255.0 million or above.",
            st["body"],
        ),
        _p(
            "Routine municipal data transmissions contain occasional exact primary-key replay duplicates and mixed ISO (YYYY-MM-DD) and Slovenian "
            "(DD.MM.YYYY) date formatting; exact duplicate keys must be counted once and all valid dates retained. No administrative records "
            "post-dating 31 December 2026 exist in the closed archive.",
            st["body"],
        ),
        _p("4. Required Parliamentary Submission Deliverables", st["h2"]),
        _p(
            "The Register Transition Directorate shall transmit two synchronized deliverables: (1) a linked Excel workbook "
            "(slovenia_2027_housing_equalization_model.xlsx) presenting each cohesion treasury's assigned ceiling tier, projected CY 2027 "
            "liability, eligible household build, all four component estimation schedules, and supporting checks; and (2) a machine-readable JSON "
            "filing manifest (slovenia_2027_equalization_filing.json) recording each treasury's assigned tier, projected liability in EUR millions, "
            "eligible households in thousands, and all four component figures for parliamentary budget entry.",
            st["body"],
        ),
    ]
    out_pdf = os.path.join(out_dir, "Parliamentary_Resolution_2027_Housing_Equalization.pdf")
    stamp = dt.datetime(2026, 12, 14, 10, 30, 0, tzinfo=LJU)
    officepdf.build(
        out_pdf,
        story,
        title="Parliamentary Resolution on the 2027 Municipal Housing Equalization Appropriation Filing",
        author="Mojca Kolar",
        subject="DZ-RS-2026-418 CY 2027 Statutory Housing Equalization Ceiling Schedule",
        footer="Republic of Slovenia | Resolution DZ-RS-2026-418 | Official Gazette Filing",
        created=stamp,
        modified=stamp,
    )


def build_all_docs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    build_parliamentary_resolution_pdf(out_dir)


if __name__ == "__main__":
    build_all_docs(os.path.join(TASK_DIR, "target"))
    print("Built Parliamentary_Resolution_2027_Housing_Equalization.pdf")
