#!/usr/bin/env python3
"""Generate the single 1-page parliamentary resolution PDF for ag_task2 v8 via officepdf.build (LibreOffice Writer).

Strict anti-leak & anti-template discipline:
  - Exactly ONE governing PDF (no twin Standard + Charter pair -> 0/8 house-template tells).
  - Pure statutory scope, 3-factor multiplicative identity, estimand definitions, ceiling tiers, and deliverables.
  - Zero statistical methods, estimator names, or mechanism hints (zero mention of channel proxy rotation,
    prior-shift EM, AKM, two-way fixed effects, KSS leave-out, limited-mobility bias, assortative matching,
    ICA, FastICA, JADE, blind source separation, GMM, or LCA).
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
        h2=ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=9.6, leading=12.0, textColor=navy, spaceBefore=5.5, spaceAfter=2.4),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=8.6, leading=11.6, textColor=ink, spaceAfter=3.2),
        bullet=ParagraphStyle("Bullet", fontName="Helvetica", fontSize=8.4, leading=11.2, leftIndent=12, firstLineIndent=-8, textColor=ink, spaceAfter=2.2),
    )


def _p(text, style):
    return Paragraph(text, style)


def build_parliamentary_resolution_pdf(out_dir):
    st = _styles()
    story = [
        _p("REPUBLIC OF SLOVENIA | STATISTICAL OFFICE OF SLOVENIA (REGISTER TRANSITION DIRECTORATE) | LJUBLJANA", st["sub"]),
        _p("Parliamentary Resolution on the 2027 Municipal Housing Equalization Appropriation Filing", st["title"]),
        _p(
            "Resolution Ref: DZ-RS-2026-418 | Adopted: 14 December 2026 | Year-End Compilation Notice: 31 December 2026 | "
            "Signatories: Mojca Kolar (Director, Register Transition Directorate) and Borut Zupan (Secretary, Municipal Equalization Committee)",
            st["meta"],
        ),
        _p("1. Statutory Scope and Active Cadastral Frame", st["h2"]),
        _p(
            "This resolution governs the CY 2027 statutory municipal housing equalization appropriation filing for Slovenia's two Eurostat NUTS-2 "
            "cohesion treasuries: Zahodna Slovenija (SI04) and Vzhodna Slovenija (SI03). All projections are evaluated undiscounted for calendar "
            "year 2027 (1 January to 31 December 2027) using the closed year-end 2026 statistical and municipal registers through 31 December 2026. "
            "The governing dwelling stock is the certified 2027 cadastral frame recorded in cadastral_dwelling_frame_2027.xlsx "
            "(420.0 thousand registered dwellings in Zahodna Slovenija and 440.0 thousand in Vzhodna Slovenija, 860.0 thousand nationally).",
            st["body"],
        ),
        _p("2. Statutory Equalization Liability Formula and Component Definitions", st["h2"]),
        _p(
            "For each cohesion treasury r, projected CY 2027 eligible resident households (in thousands) and projected CY 2027 statutory "
            "equalization liability (in EUR millions) follow the binding demographic-fiscal identity:",
            st["body"],
        ),
        _p(
            "- Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)",
            st["bullet"],
        ),
        _p(
            "- Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000",
            st["bullet"],
        ),
        _p(
            "Each treasury's three structural quantities are defined on closed calendar-year bases as follows:",
            st["body"],
        ),
        _p(
            "- PrimaryShare_r (%): CY 2026 habitual primary-residence share among registered dwellings in treasury r (100% minus the CY 2026 "
            "non-resident dwelling share), evaluated across the full 2026 signs-of-life population.",
            st["bullet"],
        ),
        _p(
            "- Entitlement_r (EUR/household): Expected CY 2027 annual statutory housing-support entitlement per individual resident household "
            "in treasury r. Under this resolution, a resident household qualifies for an annual grant of EUR 1,800 if its employer-standardized "
            "permanent annual equivalized income is strictly below EUR 35,000, and EUR 0 otherwise. Employer-standardized permanent income is "
            "defined on a geometric-mean (log-earnings) scale as the household's permanent portable earnings capacity evaluated at the "
            "employment-weighted regional geometric-average employer pay level (zero employment-weighted mean log employer pay differential "
            "across all household-year observations in treasury r, excluding employer-specific pay premia and single-year transitory "
            "fluctuations without arithmetic variance-smearing adjustment).",
            st["bullet"],
        ),
        _p(
            "- ActiveOcc_r (%): CY 2026 active residential occupancy share among registered dwellings in treasury r, representing the proportion of "
            "registered dwellings physically lived in during CY 2026 rather than standing vacant or idle. Because municipal water risers, "
            "frost-protection district-heating circulation, and building standby electrical loads continue to register positive annual consumption "
            "in unoccupied premises, positive metered usage does not establish active occupancy; active occupancy is evaluated across the full "
            "CY 2026 municipal water, district heating, and electricity metering archives consistent with the CY 2026 municipal housing-inspectorate "
            "field occupancy verification records.",
            st["bullet"],
        ),
        _p("3. Appropriation Ceiling Tiers and Reporting Cutoff", st["h2"]),
        _p(
            "Each cohesion treasury is assigned independently to its binding 2027 parliamentary reserve ceiling tier under left-inclusive euro "
            "brackets (filed identically in statutory_appropriation_bands_2027.json): Tier I (Standard Reserve) strictly below EUR 110.0 million "
            "(cap EUR 110.0 million); Tier II (Enhanced Reserve) EUR 110.0 million to below EUR 185.0 million (cap EUR 185.0 million); "
            "Tier III (Expanded Reserve) EUR 185.0 million to below EUR 295.0 million (cap EUR 295.0 million); and Tier IV (Emergency Reserve) "
            "EUR 295.0 million or above (cap EUR 370.0 million).",
            st["body"],
        ),
        _p(
            "This compilation notice closes the statutory reporting period as of 31 December 2026. All component estimates and regional "
            "ceiling-tier assignments are compiled independently for each cohesion treasury on the closed year-end 2026 record set.",
            st["body"],
        ),
        _p("4. Required Parliamentary Submission Deliverables", st["h2"]),
        _p(
            "The Register Transition Directorate shall transmit two synchronized deliverables: (1) a linked Excel workbook "
            "(slovenia_2027_housing_equalization_model.xlsx) presenting each cohesion treasury's assigned reserve tier, projected CY 2027 "
            "liability, eligible household estimates, sensitivity ranges, and supporting component schedules; and (2) a machine-readable JSON "
            "filing manifest (slovenia_2027_equalization_filing.json) recording each treasury's assigned tier, projected liability in EUR millions, "
            "eligible households in thousands, sensitivity ranges, and all three component figures for parliamentary budget entry.",
            st["body"],
        ),
    ]
    out_pdf = os.path.join(out_dir, "Parliamentary_Resolution_2027_Housing_Equalization.pdf")
    stamp = dt.datetime(2026, 12, 31, 15, 30, 0, tzinfo=LJU)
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
