#!/usr/bin/env python3
"""ag_task15/generator/pack.py -- Unified Operational Pack Builder for Klangwerk Audio GmbH (Pass 2).

Generates all 15 realistic operational files under <out>/target/ from ONE coupled platform
simulation (`core.simulate_klangwerk_platform`), applies distinct realistic Vienna business-hour
mtimes <= 2026-09-30, and cuts <out>/target.zip via `postprocess.zip_folder`.
"""
import csv
import datetime as dt
import json
import os
import sys
import numpy as np
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

AS_OF = "2026-09-30"
ORG = "Klangwerk Audio GmbH"

MONTHS_24 = [
    f"{y:04d}-{m:02d}"
    for (y, m) in (
        [(2024, 10), (2024, 11), (2024, 12)]
        + [(2025, m) for m in range(1, 13)]
        + [(2026, m) for m in range(1, 10)]
    )
]
MONTHS_18 = MONTHS_24[6:]
MONTHS_12 = MONTHS_24[12:]

DAYS_IN_MONTH = {
    "2025-10": 31, "2025-11": 30, "2025-12": 31,
    "2026-01": 31, "2026-02": 28, "2026-03": 31,
    "2026-04": 30, "2026-05": 31, "2026-06": 30,
    "2026-07": 31, "2026-08": 31, "2026-09": 30,
}

BUNDESLAENDER = [
    ("Wien", ["10", "11", "12"], 0.27),
    ("Niederoesterreich", ["20", "23", "25", "31", "34"], 0.17),
    ("Oberoesterreich", ["40", "44", "46", "48"], 0.15),
    ("Steiermark", ["80", "81", "84", "87"], 0.14),
    ("Tirol", ["60", "61", "63", "65"], 0.08),
    ("Salzburg", ["50", "52", "54", "56"], 0.07),
    ("Kaernten", ["90", "92", "95", "98"], 0.05),
    ("Vorarlberg", ["67", "68", "69"], 0.04),
    ("Burgenland", ["70", "71", "74", "75"], 0.03),
]

IMPRINT_POOL = [
    ("MF-DNH", "Donauhoerbuch Verlag", "Major_Frontlist"),
    ("MF-KRV", "Kremser Editionsgesellschaft", "Major_Frontlist"),
    ("MF-ALV", "Alpenstimme Audio GmbH", "Major_Frontlist"),
    ("MF-WLG", "Wiener Literaturhaus Audio", "Major_Frontlist"),
    ("MF-BGH", "Bregenzer Hoerbuchpresse", "Major_Frontlist"),
    ("MF-TRN", "Traunstein Verlagsgruppe Audio", "Major_Frontlist"),
    ("MF-LZN", "Linzer Hauptverlag Hoerbuch", "Major_Frontlist"),
    ("MF-SZB", "Salzach Premium Editions", "Major_Frontlist"),
    ("MF-MRZ", "Muerztal Kulturverlag Audio", "Major_Frontlist"),
    ("MF-INN", "Inntal Frontlist Audio", "Major_Frontlist"),
    ("MF-STF", "Stephansplatz Verlag Wien", "Major_Frontlist"),
    ("MF-VLD", "Velden Belletristik Audio", "Major_Frontlist"),
    ("MF-KGF", "Klagenfurter Bestseller Audio", "Major_Frontlist"),
    ("MF-WCH", "Wachau Autorenverlag", "Major_Frontlist"),
    ("MF-GRZ", "Grazer Buchhaus Hoerbuch", "Major_Frontlist"),
    ("MF-BRN", "Brennerpass Editionen", "Major_Frontlist"),
    ("MB-KLK", "Klassikerarchiv Wien", "Major_Backlist"),
    ("MB-HBG", "Habsburgische Bibliothek Audio", "Major_Backlist"),
    ("MB-ALT", "Altes Buch Hoerverlag", "Major_Backlist"),
    ("MB-RCH", "Reichenau Taschenhoerbuch", "Major_Backlist"),
    ("MB-VND", "Vindobona Sachbuch Archiv", "Major_Backlist"),
    ("MB-DRN", "Dornbirner Werkausgaben", "Major_Backlist"),
    ("MB-ELB", "Elbe-Donau Backlist GmbH", "Major_Backlist"),
    ("MB-KRM", "Krimikammer Oesterreich", "Major_Backlist"),
    ("MB-WLT", "Weltliteratur im Ohr", "Major_Backlist"),
    ("MB-HFR", "Hofburg Historie Audio", "Major_Backlist"),
    ("MB-ZLL", "Zell am See Biografien", "Major_Backlist"),
    ("MB-MRB", "Marburger Klassik Audio", "Major_Backlist"),
    ("MB-STN", "Steyrer Volksbibliothek Audio", "Major_Backlist"),
    ("MB-VLB", "Vorarlberger Werkarchiv", "Major_Backlist"),
    ("IN-NBL", "Neubau Klangwerkstatt", "Indie_Audio"),
    ("IN-GSL", "Griesplatz Audio Kollektiv", "Indie_Audio"),
    ("IN-PRG", "Praterstern Hoeratelier", "Indie_Audio"),
    ("IN-LND", "Lendviertel Wortverlag", "Indie_Audio"),
    ("IN-MHL", "Muehlviertel Independent Audio", "Indie_Audio"),
    ("IN-ZIR", "Zirbenland Hoerbucher", "Indie_Audio"),
    ("IN-SML", "Semmering Autorenstudio", "Indie_Audio"),
    ("IN-WLD", "Waldviertel Stimmen", "Indie_Audio"),
    ("IN-DCH", "Dachstein Kleinverlag Audio", "Indie_Audio"),
    ("IN-KRN", "Korneuburg Erzaehlkunst", "Indie_Audio"),
    ("IN-TUL", "Tullnerfeld Audio Press", "Indie_Audio"),
    ("IN-BDR", "Badner Kulturhoerbuch", "Indie_Audio"),
    ("IN-KUF", "Kufsteiner Wortraum", "Indie_Audio"),
    ("IN-HLL", "Hallstatt Editionen", "Indie_Audio"),
    ("IN-FDS", "Feldkirch Audio Haus", "Indie_Audio"),
    ("IN-EIS", "Eisenstadt Literaturfon", "Indie_Audio"),
    ("IN-GMN", "Gmundner Seeverlag Audio", "Indie_Audio"),
    ("IN-LBN", "Leobener Hoermanufaktur", "Indie_Audio"),
    ("IN-WRN", "Wiener Neustadt Klangbuch", "Indie_Audio"),
    ("IN-STP", "St. Poeltner Stimmenverlag", "Indie_Audio"),
    ("IN-KRE", "Kremsmuenster Hoeredition", "Indie_Audio"),
    ("IN-VLC", "Villacher Autorenkreis Audio", "Indie_Audio"),
    ("IN-SWZ", "Schwazer Bergbuch Audio", "Indie_Audio"),
    ("IN-MDG", "Moedling Wortproduktion", "Indie_Audio"),
    ("IN-KLO", "Klosterneuburg Audio Press", "Indie_Audio"),
    ("IN-BRU", "Brucknerstadt Hoerverlag", "Indie_Audio"),
    ("IN-LIE", "Lienzer Dolomiten Audio", "Indie_Audio"),
    ("IN-RFD", "Ried im Innkreis Hoerbuch", "Indie_Audio"),
    ("IN-FVR", "Favoriten Indie Audio", "Indie_Audio"),
    ("IN-OTK", "Ottakring Tonbuch", "Indie_Audio"),
    ("IN-JKB", "Jakomini Hoerprojekt", "Indie_Audio"),
    ("IN-MRH", "Mariahilf Off-Press Audio", "Indie_Audio"),
    ("IN-FLR", "Floridsdorf Spoken Word", "Indie_Audio"),
    ("IN-AND", "Andritz Unabhaengig Audio", "Indie_Audio"),
    ("IN-URF", "Urfahr Kleinkunst Audio", "Indie_Audio"),
    ("IN-GNL", "Gnigl Erzaehlwerk", "Indie_Audio"),
    ("OS-KWS", "Klangwerk Originals Wien", "Original_Studio"),
    ("OS-GZS", "Klangwerk Studio Graz", "Original_Studio"),
    ("OS-NRT", "Klangwerk Narrative Docs", "Original_Studio"),
    ("OS-DRP", "Klangwerk Daily Briefings", "Original_Studio"),
    ("OS-HSP", "Klangwerk Hoerspiel Lab", "Original_Studio"),
    ("OS-WST", "Klangwerk Wissenschaft", "Original_Studio"),
]

TRANSFERRED_IMPRINTS = [row for row in IMPRINT_POOL if row[0].startswith("IN-")][:28]
TRANSFERRED_CODES = {r[0] for r in TRANSFERRED_IMPRINTS}
REMAINING_INDIE_CODES = [r[0] for r in IMPRINT_POOL if r[0].startswith("IN-") and r[0] not in TRANSFERRED_CODES]

# Clean, natural grammatical German & English title building blocks matching language_code!
DE_FICTION_START = [
    "Winter in", "Sommer in", "Nachtzug nach", "Rueckkehr nach", "Briefe aus",
    "Abschied von", "Nebel ueber", "Morgenlicht ueber", "Spuren in", "Jahre in",
    "Stimmen aus", "Fahrt nach", "Begegnung in", "Schweigen in", "Regen ueber",
]
DE_PLACES = [
    "Wien", "Graz", "Innsbruck", "Salzburg", "Linz", "Bregenz", "Klagenfurt",
    "Krems", "Hallstatt", "Gmunden", "Villach", "Steyr", "Baden", "Semmering",
    "Kufstein", "Eisenstadt", "Feldkirch", "Lienz", "Zell am See", "Bad Ischl",
    "Dornbirn", "Leoben", "Moedling", "Tulln", "Schladming", "Triest", "Prag", "Bozen",
]
DE_NONFIC_TOPICS = [
    "Alpenbahnen", "Europarecht", "Stadtplanung", "Wirtschaftsgeschichte", "Klimapolitik",
    "Architektur", "Zeitgeschichte", "Neurobiologie", "Energieversorgung", "Kulturgeschichte",
    "Handelsrouten", "Medizingeschichte", "Forstwirtschaft", "Musikgeschichte", "Finanzmaerkte",
    "Demografie", "Verkehrspolitik", "Literaturgeschichte", "Technikgeschichte", "Gartenkunst",
]
DE_NONFIC_FMT = [
    "Einfuehrung in die", "Gespraeche ueber", "Perspektiven der", "Chronik der",
    "Grundfragen der", "Wandel in der", "Essays zur", "Geschichte der",
]
DE_SUBTITLES = [
    "", " - Band 1", " - Band 2", " - Band 3", " (Ungekuerzt)",
    " - Hoerbuchausgabe", " - Sonderedition", " - Neue Lesung", " - Teil II",
]

EN_FICTION_START = [
    "Letters from", "Winter in", "Night Train to", "Return to", "Shadows over",
    "Morning in", "The Road to", "Voices of", "A Season in", "Crossing",
]
EN_PLACES = [
    "Vienna", "Trieste", "Edinburgh", "Zurich", "Tyrol", "Danube Valley",
    "Salzburg", "Munich", "Prague", "Venice", "Geneva", "Graz", "Antwerp", "Dublin",
]
EN_NONFIC_TOPICS = [
    "Alpine Railways", "European Trade", "Urban Mobility", "Climate Economics",
    "Modern Architecture", "Cognitive Science", "Central European History",
    "Energy Transition", "Public Finance", "Classical Acoustics", "Industrial Design",
]
EN_NONFIC_FMT = [
    "A Short History of", "Essays on", "Inside", "The Future of",
    "Notes on", "Rethinking", "Foundations of",
]
EN_SUBTITLES = ["", " (Unabridged)", " - Volume 1", " - Volume 2", " - Revised Edition"]


def _make_ids(rng, prefix, count, lo, hi):
    vals = rng.choice(np.arange(lo, hi, dtype=np.int64), size=count, replace=False)
    return [f"{prefix}{int(v)}" for v in vals]


def _build_pdf_licensing_agreement(pdf_path):
    """Build authentic bilateral commercial licensing master agreement via LibreOffice Writer."""
    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("kw_title", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=13, spaceBefore=0, spaceAfter=4)
    sub_st = ParagraphStyle("kw_sub", parent=styles["Normal"], fontName="Helvetica", fontSize=9, spaceBefore=0, spaceAfter=10)
    h_st = ParagraphStyle("kw_h", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10, spaceBefore=9, spaceAfter=3)
    b_st = ParagraphStyle("kw_b", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2, spaceBefore=0, spaceAfter=5)

    story = [
        Paragraph("KLANGWERK AUDIO GMBH", title_st),
        Paragraph("MASTER PUBLISHER LICENSING AND ROYALTY SETTLEMENT AGREEMENT (AT-LIC-2025-04)", sub_st),
        Paragraph(
            "<b>Effective Date:</b> 1 April 2025  |  <b>Issuing Office:</b> Commercial Licensing, Graz  |  "
            "<b>Signatory:</b> Lukas Berger, VP Commercial Licensing", b_st
        ),
        Paragraph(
            "<b>Scope:</b> Governs digital audiobook and narrated-audio streaming and credit-redemption settlements "
            "for all active paid Austrian consumer subscriptions (STANDARD_AT and PLUS_AT) across participating "
            "external publisher groups (Major_Frontlist, Major_Backlist, Indie_Audio) and internal productions "
            "(Original_Studio).", b_st
        ),
        Spacer(1, 4),
        Paragraph("1. Subscription Revenue Basis and Austrian VAT", h_st),
        Paragraph(
            "1.1 Retail consumer subscription fees in Austria (EUR 11.99 per month for STANDARD_AT and EUR 16.99 "
            "per month for PLUS_AT) are inclusive of statutory 10.0% reduced Austrian audiobook VAT pursuant to "
            "Section 10(2) UStG. All royalty pool calculations and publisher settlements operate strictly on net "
            "ex-VAT subscription revenue (Gross Fee divided by 1.10, yielding EUR 10.90 per month for STANDARD_AT "
            "and EUR 15.4455 per month for PLUS_AT). Any optional retail catalog add-on priced in Austria is "
            "similarly converted to net ex-VAT revenue by dividing the gross retail price by 1.10.", b_st
        ),
        Paragraph("2. Qualifying Playback Telemetry and Session Deduplication", h_st),
        Paragraph(
            "2.1 Only continuous playback sessions lasting at least 30 seconds qualify for publisher royalty "
            "attribution. Short preview skips under 30 seconds carry zero royalty obligation. Where offline "
            "mobile playback clients transmit duplicate retry upload batches sharing the same playback session "
            "identifier, duplicate entries are collapsed to a single qualifying playback record prior to monthly "
            "royalty settlement.", b_st
        ),
        Paragraph("3. Monthly User-Centric Royalty Pool and Greater-Of Per-Hour Minimums", h_st),
        Paragraph(
            "3.1 For each active paid subscriber in a closed billing month, 62.0% of that subscriber's net ex-VAT "
            "monthly subscription fee (plus 62.0% of any applicable ex-VAT streaming catalog add-on fee paid by "
            "that subscriber) forms that individual subscriber's monthly listening royalty pool. That subscriber's "
            "pool is allocated across catalog groups in exact proportion to that subscriber's qualifying listening "
            "hours across all four catalog groups during the billing month (including Original_Studio hours in "
            "the subscriber's denominator).", b_st
        ),
        Paragraph(
            "3.2 External publisher group monthly remittance equals the greater of (a) the aggregate subscriber-"
            "allocated pool share for that publisher group across all active subscribers, or (b) total qualifying "
            "listening hours for that publisher group multiplied by its contractual per-hour minimum rate below. "
            "Original_Studio titles are owned outright by Klangwerk Audio GmbH and incur EUR 0.00 external "
            "publisher remittance.", b_st
        ),
        KeepTogether([
            Table(
                [
                    ["Catalog Group", "Pool Allocation Basis", "Contractual Per-Hour Minimum", "Credit Redemption Fee"],
                    ["Major_Frontlist", "62.0% subscriber pool share", "EUR 0.52 per qualifying hour", "EUR 6.45 per redeemed credit"],
                    ["Major_Backlist", "62.0% subscriber pool share", "EUR 0.36 per qualifying hour", "EUR 6.45 per redeemed credit"],
                    ["Indie_Audio", "62.0% subscriber pool share", "None (EUR 0.00 per hour)", "EUR 6.45 per redeemed credit"],
                    ["Original_Studio", "In-house (in denominator only)", "EUR 0.00 (wholly owned)", "Not credit-gated"],
                ],
                colWidths=[105, 130, 130, 125],
            ),
        ]),
        Paragraph("4. Credit-Gated Audiobook Redemption Fee", h_st),
        Paragraph(
            "4.1 Each monthly audiobook credit redeemed by a STANDARD_AT subscriber to unlock a licensed external "
            "audiobook triggers a fixed publisher settlement fee of EUR 6.45 per redeemed credit. Expired credits "
            "and declined unlock attempts without available credit balance carry EUR 0.00 settlement obligation.", b_st
        ),
        Paragraph("5. Imprint Acquisitions and Group Reassignments", h_st),
        Paragraph(
            "5.1 When an imprint changes ownership between publisher groups, qualifying listening hours on titles "
            "published under that imprint settle under the acquiring publisher group beginning on the transfer "
            "effective date recorded in the formal commercial imprint transfer schedule. Prior billing months "
            "remain settled under the historical publisher group in effect during those months.", b_st
        ),
        Paragraph("6. Monthly Remittance Statements", h_st),
        Paragraph(
            "6.1 Klangwerk Finance prepares month-end close remittance summaries in EUR at month close and issues "
            "audited final statements within fifteen business days. Routine rounding and bank clearing adjustments "
            "are absorbed in monthly remittance totals.", b_st
        ),
    ]

    officepdf.build(
        pdf_path,
        story=story,
        title="Master Publisher Licensing and Royalty Settlement Agreement",
        author="Lukas Berger",
        subject="Klangwerk Audio GmbH Publisher Licensing Terms AT-LIC-2025-04",
        footer="Klangwerk Audio GmbH  |  Graz Commercial Licensing  |  AT-LIC-2025-04",
        created=dt.datetime(2025, 3, 14, 9, 42, 0, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2025, 3, 14, 14, 18, 0, tzinfo=dt.timezone.utc),
        producer="LibreOffice 24.2",
        page_of=True,
    )


def _write_email_and_addendum(target_dir):
    email_txt = (
        "From: Katharina Hofer <k.hofer@klangwerk-audio.at>\n"
        "To: Hannah Gruber <h.gruber@klangwerk-audio.at>; Lukas Berger <l.berger@klangwerk-audio.at>; "
        "Tobias Brenner <t.brenner@klangwerk-audio.at>\n"
        "Date: Tue, 22 Sep 2026 09:14:22 +0200\n"
        "Subject: FY2027 Product Roadmap Option Sizing and Board Guardrails\n"
        "\n"
        "Team,\n"
        "\n"
        "Ahead of our Q1 FY2027 budget lock (fiscal year 1 October 2026 to 30 September 2027, evaluated as of "
        "30 September 2026), executive leadership needs a single recommendation on which one of our five product "
        "proposals to fund. Finance set a hard upfront engineering and licensing cash cap of EUR 240,000 for FY2027 "
        "(allowing at most one option, as each requires EUR 120,000 to EUR 165,000 upfront) and a binding "
        "incremental gross contribution margin floor of 42.0%, defined as (Gross Incremental Revenue ex-VAT minus "
        "Incremental Publisher or Creator Royalties) divided by Gross Incremental Revenue ex-VAT. Among options "
        "meeting both the EUR 240,000 upfront cap and the 42.0% gross margin floor, we select the option with the "
        "highest 12-month FY2027 Net Incremental Contribution (Gross Incremental Revenue ex-VAT minus Incremental "
        "Royalties or Creator Payouts minus Upfront Cost).\n"
        "\n"
        "Commercial scope of the five FY2027 candidates:\n"
        "\n"
        "1. Commuter_Audio_Companion (Upfront cost: EUR 165,000)\n"
        "   - Launches a commuter-curated 6-slot Home Shelf lineup (Major_Frontlist, Original_Studio, "
        "Major_Backlist, Original_Studio, Indie_Audio, Major_Backlist) with commute-context match boost of 1.16x "
        "on Slots 1 and 2 across 900,000 projected FY2027 Home-Shelf sessions.\n"
        "   - Each incremental expected Home-Shelf start above the baseline FY2026 6-slot shelf generates EUR 3.40 "
        "in net ex-VAT incremental revenue. Incremental shelf royalties are EUR 0.90 per net positive incremental "
        "Major_Frontlist start and EUR 0.20 per net positive incremental combined non-Frontlist start (floored at "
        "zero for each of the two buckets).\n"
        "   - Offline commute caching also retains 37,800 STANDARD_AT subscriber-months (3,150 subscriber-years "
        "at EUR 10.90/month ex-VAT). Retained Standard subscribers remain on the current 3-month credit rollover "
        "policy and incur the EUR 6.45 publisher fee on each credit they redeem.\n"
        "\n"
        "2. Unlimited_Backlist_Pass (Upfront cost: EUR 150,000)\n"
        "   - Optional add-on priced at EUR 4.95/month gross (EUR 4.50/month ex-10% Austrian VAT) offered to "
        "active subscribers averaging at least 12.0 qualifying listening hours per month, with 65.0% projected "
        "opt-in among eligible subscribers (evaluated on exact expected-value settlement across the 65.0% opting-in "
        "and 35.0% non-opting-in shares of eligible subscribers).\n"
        "   - Projected to retain EUR 670,000 in annual ex-VAT base subscription revenue among heavy listeners "
        "in addition to the 12-month add-on fees.\n"
        "   - Opting-in subscribers are projected to increase monthly Major_Backlist and Indie_Audio listening "
        "hours by +205.0% (to 3.05x baseline) and Major_Frontlist listening hours by +6.0% (to 1.06x baseline). "
        "Add-on fees and expanded listening hours settle through the bilateral publisher licensing agreement on "
        "Klangwerk's post-April-2026 imprint ownership.\n"
        "\n"
        "3. Frontlist_Spotlight_Shelf (Upfront cost: EUR 145,000)\n"
        "   - Replaces the Home Shelf with a bestseller-heavy 6-slot lineup (Major_Frontlist, Major_Frontlist, "
        "Original_Studio, Major_Frontlist, Original_Studio, Major_Backlist) carrying editorial match boost of "
        "1.22x on Slots 1, 2, and 3 across 900,000 projected FY2027 Home-Shelf sessions.\n"
        "   - Uses the identical Home-Shelf unit economics above the baseline shelf: EUR 3.40 net ex-VAT "
        "revenue per incremental expected start, EUR 0.90 per net positive incremental Major_Frontlist start, "
        "and EUR 0.20 per net positive incremental combined non-Frontlist start.\n"
        "\n"
        "4. Rollover_Credit_Plus (Upfront cost: EUR 135,000)\n"
        "   - Extends the STANDARD_AT monthly audiobook credit expiry window from 3 months to 9 months.\n"
        "   - Projected to generate EUR 680,000 in annual ex-VAT retained subscription revenue across the active "
        "STANDARD_AT base, offset by EUR 6.45 in incremental publisher credit settlement fees for every "
        "additional annual credit redeemed in long-run operation across all active Standard subscribers "
        "(12 monthly credit grants per subscriber per year).\n"
        "\n"
        "5. Podcast_AdFree_Club (Upfront cost: EUR 120,000)\n"
        "   - Standalone ad-free narrated podcast tier projected to generate EUR 540,000 in annual gross ex-VAT "
        "incremental revenue under a fixed 24.0% independent creator revenue share (EUR 129,600 creator payouts).\n"
        "\n"
        "Katharina\n"
        "\n"
        "------------------------------------------------------------------------\n"
        "From: Hannah Gruber <h.gruber@klangwerk-audio.at>\n"
        "To: Katharina Hofer <k.hofer@klangwerk-audio.at>; Lukas Berger <l.berger@klangwerk-audio.at>; "
        "Tobias Brenner <t.brenner@klangwerk-audio.at>\n"
        "Date: Fri, 25 Sep 2026 15:47:09 +0200\n"
        "Subject: Re: FY2027 Product Roadmap Option Sizing and Board Guardrails\n"
        "\n"
        "Katharina,\n"
        "\n"
        "Confirming three Finance governance points for the FY2027 sizing model:\n"
        "1. The 42.0% gross contribution margin floor is a hard board covenant. Any proposal whose incremental "
        "gross margin falls below 42.0% is ineligible for FY2027 funding regardless of gross revenue scale.\n"
        "2. All FY2027 financial figures are evaluated strictly ex-10% Austrian VAT on post-April-2026 imprint "
        "ownership. On Home-Shelf sizing, slot match boosts operate as a direct multiplicative scaling on each "
        "slot's baseline group appeal (capped at 0.95), identical to the promo boosts recorded on our four "
        "FY2026 campaign layouts; tapping Start on any Home-Shelf card launches the full-screen audiobook player "
        "directly. The baseline FY2026 6-slot shelf lineup is (Major_Frontlist, Major_Backlist, Indie_Audio, "
        "Original_Studio, Major_Backlist, Indie_Audio) with 1.00x baseline appeal on all slots.\n"
        "3. Retained-subscriber base revenue figures (37,800 retained STANDARD_AT subscriber-months under "
        "Commuter_Audio_Companion, EUR 670,000 retained base revenue under Unlimited_Backlist_Pass, and "
        "EUR 680,000 retained base revenue under Rollover_Credit_Plus) are evaluated on an incremental "
        "contribution-pool basis: baseline 62.0% streaming pool allocations on existing active subscribers are "
        "already funded in the base FY2027 operating budget and are not re-charged against retained base revenue. "
        "Only the incremental royalty lines specified for each option apply (shelf per-start royalties plus "
        "EUR 6.45 credit redemptions for Commuter_Audio_Companion; the net change in bilateral publisher "
        "settlement from the add-on fee and listening uplift for Unlimited_Backlist_Pass; and EUR 6.45 per "
        "additional unlocked annual credit redemption for Rollover_Credit_Plus).\n"
        "\n"
        "Hannah\n"
        "\n"
        "------------------------------------------------------------------------\n"
        "From: Tobias Brenner <t.brenner@klangwerk-audio.at>\n"
        "To: Katharina Hofer <k.hofer@klangwerk-audio.at>; Hannah Gruber <h.gruber@klangwerk-audio.at>; "
        "Lukas Berger <l.berger@klangwerk-audio.at>\n"
        "Date: Wed, 30 Sep 2026 18:45:12 +0200\n"
        "Subject: Re: FY2027 Product Roadmap Option Sizing and Board Guardrails\n"
        "\n"
        "All,\n"
        "\n"
        "Data engineering has closed the FY2025-FY2026 operational extracts through 30 September 2026 and "
        "published the month-end close publisher remittance summary for September. Note that intermittent "
        "offline mobile connectivity drops during FY2026 caused occasional retry upload batches in playback logs.\n"
        "\n"
        "Tobias\n"
    )
    with open(os.path.join(target_dir, "fy2027_product_proposals_email.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(email_txt)

    addendum_txt = (
        "KLANGWERK AUDIO GMBH  |  FINANCE AND CONSUMER BILLING OPERATIONS\n"
        "OPERATIONAL POLICY NOTICE: STANDARD_AT AUDIOBOOK CREDIT WALLET RULES\n"
        "Issued: 24 September 2026  |  Owner: Hannah Gruber, Finance and Royalty Controller (Vienna)\n"
        "Ref: FIN-OPS-2026-24\n"
        "\n"
        "1. Monthly Grant and Rolling Expiry Order\n"
        "Each active STANDARD_AT subscriber receives exactly 1 audiobook credit at the start of every closed "
        "billing month. Credits are tracked in monthly vintage lots and expire once an unredeemed lot reaches "
        "the active rolling expiry cap (currently 3 months; 9 months under the proposed Rollover_Credit_Plus "
        "rule).\n"
        "\n"
        "Monthly wallet processing executes in the following fixed sequence:\n"
        "  (a) Aging and expiry: any unredeemed credit lot that has reached the rolling expiry cap expires "
        "first at the opening of the billing month and is written off with EUR 0.00 publisher liability.\n"
        "  (b) Monthly grant: 1 fresh credit lot is added to the subscriber's wallet at age 0.\n"
        "  (c) FIFO redemption: credit-gated audiobook unlocks requested during the month consume the oldest "
        "unexpired credit lots first (First-In, First-Out).\n"
        "\n"
        "2. Zero-Balance Handling and Retained Subscriber Treatment\n"
        "When a STANDARD_AT subscriber's wallet balance reaches 0 credits during a billing month, additional "
        "credit-gated unlock attempts are declined by the entitlement service without creating a negative "
        "balance or automatic backorder into subsequent months.\n"
        "\n"
        "Under Commuter_Audio_Companion, retained STANDARD_AT subscribers remain governed by the existing "
        "3-month rolling expiry cap, and each retained subscriber-month is costed at EUR 6.45 multiplied by "
        "the long-run periodic 3-month cap credit redemption rate.\n"
    )
    with open(os.path.join(target_dir, "wallet_rollover_addendum.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(addendum_txt)


def _simulate_fifo_full_ledger(demand_mat, cap_months=3, burn_in=72):
    """Exact FIFO credit-lot replay returning full 24-month realized ledger arrays."""
    n_u, t_tot = demand_mat.shape
    t_obs = t_tot - burn_in
    buckets = np.zeros((n_u, cap_months), dtype=np.int32)
    red_obs = np.zeros((n_u, t_obs), dtype=np.int32)
    exp_obs = np.zeros((n_u, t_obs), dtype=np.int32)
    unmet_obs = np.zeros((n_u, t_obs), dtype=np.int32)
    end_bal = np.zeros((n_u, t_obs), dtype=np.int32)
    for t in range(t_tot):
        exp_t = buckets[:, cap_months - 1].copy()
        buckets[:, 1:] = buckets[:, :-1]
        buckets[:, 0] = 1
        rem = demand_mat[:, t].astype(np.int32).copy()
        red_t = np.zeros(n_u, dtype=np.int32)
        for age in range(cap_months - 1, -1, -1):
            take = np.minimum(rem, buckets[:, age])
            buckets[:, age] -= take
            rem -= take
            red_t += take
        if t >= burn_in:
            k = t - burn_in
            red_obs[:, k] = red_t
            exp_obs[:, k] = exp_t
            unmet_obs[:, k] = rem
            end_bal[:, k] = buckets.sum(axis=1)
    return red_obs, exp_obs, unmet_obs, end_bal


def build_pack(out_root, seed=core.PRIMARY_SEED):
    """Build all 15 operational files under <out_root>/target/ and zip to <out_root>/target.zip."""
    target_dir = os.path.join(out_root, "target")
    os.makedirs(target_dir, exist_ok=True)
    for fn in os.listdir(target_dir):
        fp = os.path.join(target_dir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    world = core.simulate_klangwerk_platform(seed)
    n_users = world["n_users"]
    n_std = world["n_std"]
    is_plus = world["is_plus"]
    fee_ex_vat = world["fee_ex_vat"]
    H = world["H_user_pub"]
    std_idx = world["wallet"]["std_idx"]

    rng_pack = np.random.default_rng(seed + 1500)

    # ------------------------------------------------------------------
    # 1. Subscribers (18,420 active accounts, organic non-step IDs)
    # ------------------------------------------------------------------
    user_ids = _make_ids(rng_pack, "KW-AT-", n_users, 1_104_000, 9_890_000)
    bl_probs = [b[2] for b in BUNDESLAENDER]
    bl_choices = rng_pack.choice(len(BUNDESLAENDER), size=n_users, p=bl_probs)
    signup_base = dt.date(2021, 10, 12)
    signup_offsets = rng_pack.integers(0, 1075, size=n_users)  # up to 2024-09-21 (< 2024-10-01!)

    sub_order = rng_pack.permutation(n_users)
    with open(os.path.join(target_dir, "subscribers_2025_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["user_id", "plan_code", "monthly_gross_eur", "currency", "signup_date",
                    "bundesland", "postcode_prefix", "account_status"])
        for u in sub_order:
            bl_name, pfx_list, _ = BUNDESLAENDER[int(bl_choices[u])]
            pfx = pfx_list[int(rng_pack.integers(0, len(pfx_list)))]
            sd = signup_base + dt.timedelta(days=int(signup_offsets[u]))
            plan = "PLUS_AT" if is_plus[u] else "STANDARD_AT"
            gross = f"{core.PLUS_MONTHLY_GROSS_EUR:.2f}" if is_plus[u] else f"{core.STD_MONTHLY_GROSS_EUR:.2f}"
            w.writerow([user_ids[u], plan, gross, "EUR", sd.isoformat(), bl_name, pfx, "ACTIVE"])

    # ------------------------------------------------------------------
    # 2. Catalog Titles (2,400 titles, language-matched & era-matched!) & Imprint Transfers
    # ------------------------------------------------------------------
    n_titles = 2400
    title_ids = _make_ids(rng_pack, "TT-", n_titles, 120_000, 989_000)
    mf_codes = [r[0] for r in IMPRINT_POOL if r[2] == "Major_Frontlist"]
    mb_codes = [r[0] for r in IMPRINT_POOL if r[2] == "Major_Backlist"]
    tr_codes = [r[0] for r in TRANSFERRED_IMPRINTS]
    ri_codes = list(REMAINING_INDIE_CODES)
    os_codes = [r[0] for r in IMPRINT_POOL if r[2] == "Original_Studio"]

    cat_rows = []
    title_runtime_sec = {}
    titles_by_bucket = {
        "mf_native": [],
        "mf_xfer": [],
        "mb": [],
        "indie_rem": [],
        "orig": [],
    }
    # Era-matched release windows (Major_Frontlist: 2024-2026; Major_Backlist: 2012-2023; etc.)
    bucket_specs = [
        ("mf_native", 440, mf_codes, "Major_Frontlist", dt.date(2024, 1, 10), 980),
        ("mf_xfer", 520, tr_codes, "Indie_Audio", dt.date(2021, 3, 1), 1990),
        ("mb", 680, mb_codes, "Major_Backlist", dt.date(2012, 2, 1), 4320),
        ("indie_rem", 340, ri_codes, "Indie_Audio", dt.date(2018, 4, 1), 3050),
        ("orig", 420, os_codes, "Original_Studio", dt.date(2021, 6, 1), 1920),
    ]
    t_cursor = 0
    langs = ["de-AT", "de-DE", "en-GB", "en-US"]
    lang_p = [0.46, 0.34, 0.11, 0.09]
    used_names = set()
    for bkey, cnt, codes, orig_grp, r_start, r_span in bucket_specs:
        for j in range(cnt):
            tid = title_ids[t_cursor]
            t_cursor += 1
            imp = codes[int(rng_pack.integers(0, len(codes)))]
            lg = langs[int(rng_pack.choice(4, p=lang_p))]
            if bkey == "orig" and lg.startswith("en"):
                lg = "de-AT"  # Klangwerk Originals are Austrian German productions
            for attempt in range(40):
                if lg.startswith("de"):
                    if rng_pack.random() < 0.55:
                        p1 = DE_FICTION_START[int(rng_pack.integers(0, len(DE_FICTION_START)))]
                        p2 = DE_PLACES[int(rng_pack.integers(0, len(DE_PLACES)))]
                        sub = DE_SUBTITLES[int(rng_pack.integers(0, len(DE_SUBTITLES)))]
                        nm = f"{p1} {p2}{sub}"
                    else:
                        p1 = DE_NONFIC_FMT[int(rng_pack.integers(0, len(DE_NONFIC_FMT)))]
                        p2 = DE_NONFIC_TOPICS[int(rng_pack.integers(0, len(DE_NONFIC_TOPICS)))]
                        sub = DE_SUBTITLES[int(rng_pack.integers(0, len(DE_SUBTITLES)))]
                        nm = f"{p1} {p2}{sub}"
                    if attempt >= 15:
                        nm = f"{nm} ({1990 + int(rng_pack.integers(0, 36))})"
                else:
                    if rng_pack.random() < 0.55:
                        p1 = EN_FICTION_START[int(rng_pack.integers(0, len(EN_FICTION_START)))]
                        p2 = EN_PLACES[int(rng_pack.integers(0, len(EN_PLACES)))]
                        sub = EN_SUBTITLES[int(rng_pack.integers(0, len(EN_SUBTITLES)))]
                        nm = f"{p1} {p2}{sub}"
                    else:
                        p1 = EN_NONFIC_FMT[int(rng_pack.integers(0, len(EN_NONFIC_FMT)))]
                        p2 = EN_NONFIC_TOPICS[int(rng_pack.integers(0, len(EN_NONFIC_TOPICS)))]
                        sub = EN_SUBTITLES[int(rng_pack.integers(0, len(EN_SUBTITLES)))]
                        nm = f"{p1} {p2}{sub}"
                    if attempt >= 15:
                        nm = f"{nm} ({1990 + int(rng_pack.integers(0, 36))})"
                if nm not in used_names:
                    used_names.add(nm)
                    break
            # Realistic audiobook runtimes: 5.5 to 24.5 hours (so individual sessions <= 4.2 hr are always < runtime!)
            rt = round(float(np.clip(rng_pack.lognormal(2.25, 0.30), 5.2, 24.8)), 2)
            rday = r_start + dt.timedelta(days=int(rng_pack.integers(0, r_span)))
            if rday > dt.date(2026, 9, 18):
                rday = dt.date(2026, 9, 18)
            cat_rows.append((tid, nm, imp, orig_grp, f"{rt:.2f}", rday.isoformat(), lg))
            title_runtime_sec[tid] = int(rt * 3600)
            titles_by_bucket[bkey].append(tid)

    cat_order = rng_pack.permutation(n_titles)
    with open(os.path.join(target_dir, "catalog_titles.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["title_id", "title_name", "imprint_code", "publisher_group_orig",
                    "runtime_hours", "release_date", "language_code"])
        for idx in cat_order:
            w.writerow(cat_rows[int(idx)])

    xfer_ids = _make_ids(rng_pack, "XFR-26-", len(TRANSFERRED_IMPRINTS), 1040, 8990)
    with open(os.path.join(target_dir, "imprint_transfers_2026.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("transfer_id\timprint_code\timprint_name\tprior_publisher_group\tnew_publisher_group\t"
                "effective_date\tacquiring_contract_ref\n")
        for idx, (imp_c, imp_nm, _) in enumerate(TRANSFERRED_IMPRINTS):
            f.write(f"{xfer_ids[idx]}\t{imp_c}\t{imp_nm}\tIndie_Audio\tMajor_Frontlist\t2026-04-01\t"
                    f"AT-LIC-2025-04-AMD-Q2\n")

    # ------------------------------------------------------------------
    # 3. Listening Sessions (12 closed FY2026 months, realistic <= 4.5 hr per session!)
    #    & Monthly Publisher Royalty Statements (18 months: 2025-04..2026-09)
    # ------------------------------------------------------------------
    rng_sess = np.random.default_rng(core.PRIMARY_SEED + 888)
    ms = np.array([
        0.96, 0.94, 0.91, 1.06, 1.09, 0.99,
        1.02, 1.05, 1.14, 1.08, 0.98, 0.97,
        0.98, 0.96, 0.94, 1.05, 1.07, 1.00,
    ])
    raw_h1 = ms[6:12, None, None] * rng_sess.lognormal(0.0, 0.035, size=(6, n_users, 4))
    raw_h2 = ms[12:18, None, None] * rng_sess.lognormal(0.0, 0.035, size=(6, n_users, 4))
    raw_h2 = raw_h2 / raw_h2.mean(axis=0, keepdims=True)
    raw_h1 = raw_h1 / raw_h1.mean(axis=0, keepdims=True) * ms[6:12].mean()
    H_12 = np.concatenate([H[None, :, :] * raw_h1, H[None, :, :] * raw_h2], axis=0)

    is_xfer = rng_sess.random((12, n_users)) < world["transferred_imprint_share_of_mf"]
    dur_sec_12 = np.rint(H_12 * 3600.0).astype(np.int64)
    qual_mask = dur_sec_12 >= 30

    # Recompute exact 18-month statements tying 2025-10..2026-09 directly to cut session table!
    rng_stmt = np.random.default_rng(seed + 1901)
    inv_ids = _make_ids(rng_stmt, "REM-", 72, 20400, 98700)
    stmt_rows = []
    inv_c = 0
    for m_idx, ym in enumerate(MONTHS_18):
        st_core = world["monthly_statements"][m_idx]
        if m_idx < 6:
            hrs_g = st_core["total_hrs"]
            pay_g = st_core["stmt_pay"]
        else:
            k = m_idx - 6
            Hm_eff = (dur_sec_12[k] * qual_mask[k]) / 3600.0
            if k < 6:
                sh = np.where(is_xfer[k], Hm_eff[:, 0], 0.0)
                Hm_eff[:, 0] -= sh
                Hm_eff[:, 2] += sh
            _, true_p, _ = core._settle_royalties(Hm_eff, fee_ex_vat)
            noise = rng_stmt.normal(0.0, 310.0, size=4)
            noise[3] = 0.0
            pay_g = np.maximum(0.0, true_p + noise)
            pay_g[3] = 0.0
            hrs_g = Hm_eff.sum(axis=0)
        status_str = "MONTH_END_CLOSE" if ym == "2026-09" else "AUDITED_FINAL"
        for g_i, g_nm in enumerate(core.PUB_GROUPS):
            stmt_rows.append((
                ym, g_nm, f"{hrs_g[g_i]:.2f}", f"{pay_g[g_i]:.2f}", status_str, inv_ids[inv_c]
            ))
            inv_c += 1

    with open(os.path.join(target_dir, "publisher_royalty_statements_2025_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["statement_month", "publisher_group", "reported_qualifying_hours",
                    "remitted_royalty_eur", "settlement_basis_status", "invoice_ref"])
        w.writerows(stmt_rows)

    # Emit listening_sessions_2025_2026.csv splitting any cell > 16,200 sec (4.5 hr) into
    # realistic individual listening sessions (all <= 4.5 hr < title.runtime_hours!) while
    # preserving EXACT user-month-publisher total seconds!
    mf_nat_arr = np.array(titles_by_bucket["mf_native"])
    mf_xfr_arr = np.array(titles_by_bucket["mf_xfer"])
    mb_arr = np.array(titles_by_bucket["mb"])
    ind_arr = np.array(titles_by_bucket["indie_rem"])
    org_arr = np.array(titles_by_bucket["orig"])
    uid_arr = np.array(user_ids)
    os_choices = np.array(["iOS", "Android", "CarPlay", "AndroidAuto"])
    os_probs = [0.49, 0.36, 0.09, 0.06]

    MAX_SESS_SEC = 16_200  # 4.5 hours max per individual session (< 5.2 hr min runtime!)
    # Count exact split sessions beforehand to pre-allocate unique non-constant-step session IDs
    chunks_mat = np.where(qual_mask, np.maximum(1, (dur_sec_12 + MAX_SESS_SEC - 1) // MAX_SESS_SEC), 0)
    n_qual_sessions = int(chunks_mat.sum())
    n_skips = 18_427
    n_unique_sess = n_qual_sessions + n_skips

    rng_sid = np.random.default_rng(seed + 2105)
    sid_steps = rng_sid.integers(1, 7, size=n_unique_sess, dtype=np.int64)
    sid_nums = 10_400_000 + np.cumsum(sid_steps)
    rng_sid.shuffle(sid_nums)

    sess_path = os.path.join(target_dir, "listening_sessions_2025_2026.csv")
    sess_cursor = 0
    total_sess_rows = 0
    dup_rows_written = 0
    skip_rows_written = 0
    with open(sess_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("session_id,sync_batch_id,user_id,title_id,billing_month,session_date,duration_sec,client_platform,playback_mode\n")
        for k, ym in enumerate(MONTHS_12):
            dim = DAYS_IN_MONTH[ym]
            m_lines = []
            batch_base = 40_100 + k * 700
            for g_i in range(4):
                u_idx = np.where(qual_mask[k, :, g_i])[0]
                durs_all = dur_sec_12[k, u_idx, g_i]
                n_ch_all = chunks_mat[k, u_idx, g_i]
                # Expand users with n_ch > 1 into individual realistic sessions!
                u_rep = np.repeat(u_idx, n_ch_all)
                m_cnt = len(u_rep)
                # Build exact split durations summing to durs_all[i] with each part <= MAX_SESS_SEC and >= 30
                dur_rep = np.empty(m_cnt, dtype=np.int64)
                pos = 0
                for d_tot, nc in zip(durs_all, n_ch_all):
                    if nc == 1:
                        dur_rep[pos] = d_tot
                        pos += 1
                    else:
                        base_d = d_tot // nc
                        rem_d = d_tot - base_d * nc
                        # Slight deterministic jitter within +/- 12% keeping every chunk <= MAX_SESS_SEC
                        parts = np.full(nc, base_d, dtype=np.int64)
                        parts[:rem_d] += 1
                        if nc >= 2:
                            jitter = int(min(base_d // 5, MAX_SESS_SEC - parts[0]))
                            if jitter > 30:
                                parts[0] += jitter // 2
                                parts[-1] -= jitter // 2
                        dur_rep[pos:pos + nc] = parts
                        pos += nc

                sids = sid_nums[sess_cursor:sess_cursor + m_cnt]
                sess_cursor += m_cnt
                days = rng_sid.integers(1, dim + 1, size=m_cnt)
                devs = rng_sid.choice(os_choices, size=m_cnt, p=os_probs)
                off = (rng_sid.random(m_cnt) < 0.27).astype(np.int32)
                bnums = batch_base + rng_sid.integers(0, 520, size=m_cnt)
                if g_i == 0:
                    xf = is_xfer[k, u_rep]
                    tids = np.where(
                        xf,
                        mf_xfr_arr[rng_sid.integers(0, len(mf_xfr_arr), size=m_cnt)],
                        mf_nat_arr[rng_sid.integers(0, len(mf_nat_arr), size=m_cnt)],
                    )
                elif g_i == 1:
                    tids = mb_arr[rng_sid.integers(0, len(mb_arr), size=m_cnt)]
                elif g_i == 2:
                    tids = ind_arr[rng_sid.integers(0, len(ind_arr), size=m_cnt)]
                else:
                    tids = org_arr[rng_sid.integers(0, len(org_arr), size=m_cnt)]

                dup_mask = (off == 1) & (rng_sid.random(m_cnt) < 0.165)
                uids_sel = uid_arr[u_rep]
                for i in range(m_cnt):
                    sid_str = f"LS-{int(sids[i])}"
                    b_str = f"SB-{int(bnums[i])}"
                    sdate = f"{ym}-{int(days[i]):02d}"
                    pmode = "OFFLINE" if int(off[i]) == 1 else "STREAMING"
                    line = f"{sid_str},{b_str},{uids_sel[i]},{tids[i]},{ym},{sdate},{int(dur_rep[i])},{devs[i]},{pmode}\n"
                    m_lines.append(line)
                    if dup_mask[i]:
                        m_lines.append(
                            f"{sid_str},{b_str}-R1,{uids_sel[i]},{tids[i]},{ym},{sdate},{int(dur_rep[i])},{devs[i]},OFFLINE\n"
                        )
                        dup_rows_written += 1

            # Inject organic <30 sec preview skips
            n_sk_m = (n_skips // 12) + int(rng_sid.integers(-180, 185))
            if k == 11:
                n_sk_m = n_skips - skip_rows_written
            n_sk_m = max(500, min(n_sk_m, n_unique_sess - sess_cursor))
            sk_sids = sid_nums[sess_cursor:sess_cursor + n_sk_m]
            sess_cursor += n_sk_m
            sk_u = rng_sid.integers(0, n_users, size=n_sk_m)
            sk_t = np.array(title_ids)[rng_sid.integers(0, n_titles, size=n_sk_m)]
            sk_d = rng_sid.integers(1, dim + 1, size=n_sk_m)
            sk_dur = rng_sid.integers(4, 30, size=n_sk_m)
            sk_dev = rng_sid.choice(os_choices, size=n_sk_m, p=os_probs)
            sk_b = batch_base + rng_sid.integers(0, 520, size=n_sk_m)
            for i in range(n_sk_m):
                m_lines.append(
                    f"LS-{int(sk_sids[i])},SB-{int(sk_b[i])},{uid_arr[sk_u[i]]},{sk_t[i]},{ym},"
                    f"{ym}-{int(sk_d[i]):02d},{int(sk_dur[i])},{sk_dev[i]},STREAMING\n"
                )
            skip_rows_written += n_sk_m

            perm_m = rng_sid.permutation(len(m_lines))
            f.write("".join(m_lines[int(p)] for p in perm_m))
            total_sess_rows += len(m_lines)

    # ------------------------------------------------------------------
    # 4. Home-Shelf Layouts (with 4 historical promo-boosted layouts!) & Weekly Slot Metrics
    # ------------------------------------------------------------------
    layout_ids = [f"LYT-{i + 1:02d}" for i in range(len(core.SHELF_TEMPLATES))]
    with open(os.path.join(target_dir, "home_shelf_layouts_2026.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("layout_id\tlayout_category\tslot_1\tslot_2\tslot_3\tslot_4\tslot_5\tslot_6\t"
                "slot_1_boost\tslot_2_boost\tslot_3_boost\tslot_4_boost\tslot_5_boost\tslot_6_boost\n")
        for l_i, (tpl, bst) in enumerate(zip(core.SHELF_TEMPLATES, core.SHELF_TEMPLATE_BOOSTS)):
            slots_s = "\t".join(core.PUB_GROUPS[g] for g in tpl)
            bst_s = "\t".join(f"{b:.2f}" for b in bst)
            cat_lbl = "HISTORICAL_FY26_PROMO" if any(b > 1.001 for b in bst) else "HISTORICAL_FY26"
            f.write(f"{layout_ids[l_i]}\t{cat_lbl}\t{slots_s}\t{bst_s}\n")
        base_s = "\t".join(core.BASELINE_SHELF_LINEUP)
        f.write(f"BASELINE_FY26\tBASELINE_REF\t{base_s}\t1.00\t1.00\t1.00\t1.00\t1.00\t1.00\n")
        for opt_nm, lid in (("Commuter_Audio_Companion", "PROPOSED_COMPANION"),
                            ("Frontlist_Spotlight_Shelf", "PROPOSED_SPOTLIGHT")):
            cfg = core.OPTIONS[opt_nm]
            sl_s = "\t".join(cfg["shelf_lineup"])
            bo_s = "\t".join(f"{b:.2f}" for b in cfg["slot_appeal_boost"])
            f.write(f"{lid}\tPROPOSED_FY27\t{sl_s}\t{bo_s}\n")

    # Feature titles strictly aligned with H1 pre-transfer vs H2 post-transfer imprint ownership!
    rng_sh = np.random.default_rng(seed + 3301)
    sh = world["shelf"]
    week0 = dt.date(2025, 10, 6)
    weeks_52 = [(week0 + dt.timedelta(days=7 * w_i)).isoformat() for w_i in range(52)]
    shelf_titles_h1 = {
        0: titles_by_bucket["mf_native"],                                   # strictly pre-transfer MF!
        1: titles_by_bucket["mb"],
        2: titles_by_bucket["indie_rem"] + titles_by_bucket["mf_xfer"],     # pre-transfer Indie!
        3: titles_by_bucket["orig"],
    }
    shelf_titles_h2 = {
        0: titles_by_bucket["mf_native"] + titles_by_bucket["mf_xfer"],     # post-transfer MF!
        1: titles_by_bucket["mb"],
        2: titles_by_bucket["indie_rem"],                                   # post-transfer Indie!
        3: titles_by_bucket["orig"],
    }
    surfaces = ["iOS_Home", "Android_Home", "CarPlay_Browse"]
    surf_p = [0.54, 0.37, 0.09]

    shelf_rows = []
    for half_idx, (impr_h, starts_h, wk_slice, tpools) in enumerate([
        (sh["tpl_impr_h1"], sh["tpl_starts_h1"], weeks_52[:26], shelf_titles_h1),
        (sh["tpl_impr_h2"], sh["tpl_starts_h2"], weeks_52[26:], shelf_titles_h2),
    ]):
        for l_i, tpl in enumerate(core.SHELF_TEMPLATES):
            lid = layout_ids[l_i]
            tot_l = int(impr_h[l_i, 0])
            wk_w = rng_sh.dirichlet(np.full(26, 4.5))
            wk_impr = rng_sh.multinomial(tot_l, wk_w)
            for k in range(6):
                g = tpl[k]
                tpool = tpools[g]
                tot_st_k = int(starts_h[l_i, k])
                wk_st = np.zeros(26, dtype=np.int64)
                rem_st = tot_st_k
                rem_im = int(wk_impr.sum())
                for w_i in range(26):
                    cap_w = int(wk_impr[w_i])
                    if w_i == 25:
                        st_w = rem_st
                    elif rem_st <= 0 or cap_w <= 0:
                        st_w = 0
                    elif rem_st >= rem_im:
                        st_w = cap_w
                    else:
                        st_w = int(rng_sh.hypergeometric(rem_st, rem_im - rem_st, cap_w))
                    wk_st[w_i] = st_w
                    rem_st -= st_w
                    rem_im -= cap_w
                assert int(wk_st.sum()) == tot_st_k
                for w_i, wk_dt in enumerate(wk_slice):
                    cap_w = int(wk_impr[w_i])
                    st_w = int(wk_st[w_i])
                    if cap_w == 0:
                        continue
                    n_feat = min(cap_w, int(rng_sh.integers(5, 10)))
                    feat_t = rng_sh.choice(tpool, size=n_feat, replace=False)
                    if n_feat == 1:
                        chunks_im = np.array([cap_w], dtype=np.int64)
                    else:
                        extra = rng_sh.multinomial(cap_w - n_feat, rng_sh.dirichlet(np.full(n_feat, 2.2)))
                        chunks_im = 1 + extra
                    r_st, r_im = st_w, cap_w
                    for fi in range(n_feat):
                        ci = int(chunks_im[fi])
                        if fi == n_feat - 1:
                            si = r_st
                        elif r_st <= 0:
                            si = 0
                        elif r_st >= r_im:
                            si = ci
                        else:
                            si = int(rng_sh.hypergeometric(r_st, r_im - r_st, ci))
                        r_st -= si
                        r_im -= ci
                        surf = surfaces[int(rng_sh.choice(3, p=surf_p))]
                        shelf_rows.append((wk_dt, lid, k + 1, str(feat_t[fi]), ci, si, surf))

    with open(os.path.join(target_dir, "home_shelf_slot_metrics_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["week_start", "layout_id", "slot_pos", "title_id", "impressions", "starts", "app_surface"])
        w.writerows(shelf_rows)

    # ------------------------------------------------------------------
    # 5. Credit Wallet Monthly Ledger (14,857 x 24 = 356,568 rows) & Entitlement Log
    # ------------------------------------------------------------------
    red3_obs, exp3_obs, unmet3_obs, end_bal3 = _simulate_fifo_full_ledger(
        world["wallet"]["demand_mat"], cap_months=3, burn_in=world["wallet"]["t_burn_gen"]
    )
    assert np.array_equal(red3_obs, world["wallet"]["red3_obs"])
    assert np.array_equal(unmet3_obs, world["wallet"]["unmet3_obs"])

    std_uids = [user_ids[int(u)] for u in std_idx]
    wal_path = os.path.join(target_dir, "credit_wallet_monthly_2024_2026.csv")
    with open(wal_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("user_id,year_month,plan_code,credits_granted,credits_redeemed,credits_expired,ending_balance\n")
        for t, ym in enumerate(MONTHS_24):
            r_col = red3_obs[:, t]
            e_col = exp3_obs[:, t]
            b_col = end_bal3[:, t]
            lines_t = [
                f"{std_uids[i]},{ym},STANDARD_AT,1,{int(r_col[i])},{int(e_col[i])},{int(b_col[i])}\n"
                for i in range(n_std)
            ]
            f.write("".join(lines_t))

    rng_ent = np.random.default_rng(seed + 4409)
    ch_arr = np.array(["iOS_App", "Android_App", "Web_Store"])
    ch_p = [0.52, 0.36, 0.12]
    ent_path = os.path.join(target_dir, "catalog_entitlement_log_2024_2026.csv")
    ent_rows_written = 0
    with open(ent_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("user_id,year_month,entitlement_outcome,request_count,channel\n")
        for t, ym in enumerate(MONTHS_24):
            m_lines = []
            r_idx = np.where(red3_obs[:, t] > 0)[0]
            chs = rng_ent.choice(ch_arr, size=len(r_idx), p=ch_p)
            for j, i in enumerate(r_idx):
                m_lines.append(f"{std_uids[i]},{ym},GRANTED_CREDIT,{int(red3_obs[i, t])},{chs[j]}\n")
            u_idx = np.where(unmet3_obs[:, t] > 0)[0]
            chs_u = rng_ent.choice(ch_arr, size=len(u_idx), p=ch_p)
            for j, i in enumerate(u_idx):
                m_lines.append(f"{std_uids[i]},{ym},DENIED_ZERO_BALANCE,{int(unmet3_obs[i, t])},{chs_u[j]}\n")
            inc_u = np.where(rng_ent.random(n_users) < 0.265)[0]
            inc_cnt = rng_ent.integers(1, 7, size=len(inc_u))
            chs_i = rng_ent.choice(ch_arr, size=len(inc_u), p=ch_p)
            for j, u in enumerate(inc_u):
                m_lines.append(f"{user_ids[int(u)]},{ym},GRANTED_INCLUDED_CATALOG,{int(inc_cnt[j])},{chs_i[j]}\n")
            perm_e = rng_ent.permutation(len(m_lines))
            f.write("".join(m_lines[int(p)] for p in perm_e))
            ent_rows_written += len(m_lines)

    # ------------------------------------------------------------------
    # 6. Governing Documents
    # ------------------------------------------------------------------
    _build_pdf_licensing_agreement(os.path.join(target_dir, "publisher_licensing_agreement.pdf"))
    _write_email_and_addendum(target_dir)

    # ------------------------------------------------------------------
    # 7. Three Unlabelled Operational Distractors (Realism-Aligned!)
    # ------------------------------------------------------------------
    rng_dist = np.random.default_rng(seed + 5511)
    # Distractor 1: voice_narrator_bookings_2026.tsv (STRICTLY Original_Studio titles!)
    narrators = [
        "Stefan Pichler", "Miriam Leitner", "Florian Moser", "Clara Lindner",
        "Philipp Winkler", "Johanna Reiter", "Lukas Baumgartner", "Theresa Eder",
        "Matthias Wallner", "Sophie Hoelzl", "Daniel Krenn", "Katrin Maier",
        "Sebastian Ebner", "Verena Stadler", "Andreas Pucher", "Elena Koller",
    ]
    booths = ["Graz-Booth-A", "Graz-Booth-B", "Wien-Neubau-1", "Wien-Neubau-2", "Wien-Studio-3"]
    orig_tids = titles_by_bucket["orig"]
    n_bk = 347
    bk_ids = _make_ids(rng_dist, "ST-BK-", n_bk, 3100, 9980)
    bk_base = dt.date(2025, 10, 2)
    with open(os.path.join(target_dir, "voice_narrator_bookings_2026.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("booking_id\tstudio_booth\tnarrator_name\ttitle_id\tsession_date\tbooked_hours\tengineer_fee_eur\tstatus\n")
        for i in range(n_bk):
            sd = bk_base + dt.timedelta(days=int(rng_dist.integers(0, 360)))
            tid = orig_tids[int(rng_dist.integers(0, len(orig_tids)))]
            hrs = round(float(rng_dist.uniform(2.5, 9.5)), 1)
            fee = round(hrs * float(rng_dist.uniform(78.0, 124.0)), 2)
            st = "COMPLETED" if sd <= dt.date(2026, 9, 25) else "SCHEDULED"
            f.write(
                f"{bk_ids[i]}\t{booths[int(rng_dist.integers(0, len(booths)))]}\t"
                f"{narrators[int(rng_dist.integers(0, len(narrators)))]}\t{tid}\t{sd.isoformat()}\t"
                f"{hrs:.1f}\t{fee:.2f}\t{st}\n"
            )

    # Distractor 2: app_store_reviews_2026.ndjson (platform-matched, rating-matched, monotonic version!)
    pos_ios = [
        "Stabile Wiedergabe auf dem iPhone, Kapitelspruenge laufen fluessig.",
        "CarPlay funktioniert im Berufsverkehr zuverlaessig und uebersichtlich.",
        "Offline-Downloads fuer die Zugfahrt laden schnell auf iPad und iPhone.",
        "Starke Auswahl an oesterreichischen Hoerbuechern und klare Sprecherstimmen.",
        "Lesezeichen synchronisieren sauber zwischen meinen Apple-Geraeten.",
        "Angenehme Geschwindigkeitseinstellung und ruhige Gestaltung fuer abends.",
        "Eigenproduktionen aus Wien und Graz ueberzeugen klanglich sehr.",
        "Nach dem Fruehjahrs-Update oeffnet die Bibliothek spuerbar zuegiger.",
    ]
    pos_and = [
        "Laeuft auf meinem Android-Telefon ohne Aussetzer auch bei schwachem Netz.",
        "Android Auto bedient sich beim Pendeln angenehm direkt und stabil.",
        "Gute Auswahl an deutschsprachigen Hoerbuechern, Download klappt rasch.",
        "Tonqualitaet ueber Bluetooth-Kopfhoerer ist sehr klar und ausgewogen.",
        "Hoerfortschritt bleibt zwischen Tablet und Smartphone sauber synchron.",
        "Die neuen Reihen aus den Grazer Studios hoere ich gerne auf langen Strecken.",
        "Uebersichtliche Merkliste und schneller Zugriff auf begonnene Kapitel.",
        "Akkulaufzeit beim Offline-Hoeren ist deutlich besser geworden.",
    ]
    mid_all = [
        "Solide Hoerbuch-App, der Schlaftimer koennte feinere Minutenstufen bieten.",
        "Guter Katalog, die Suche nach mehrteiligen Reihen braucht manchmal zwei Anlaeufe.",
        "Wiedergabe passt, fuer den Nachtmodus wuensche ich mir waermere Kontraste.",
        "Insgesamt brauchbar, nur die Filter nach Sprechern sind noch recht knapp.",
        "Downloads laufen ordentlich, aber das Sortieren grosser Merklisten ist umstaendlich.",
        "Ordentliche Auswahl, bei aelteren Klassikern fehlen gelegentlich Kapitelnamen.",
    ]
    neg_ios = [
        "Download ueber Mobilfunk brach gestern zweimal auf dem iPhone ab.",
        "Nach dem juengsten iOS-Update vergass die App zweimal meine letzte Position.",
        "CarPlay trennte heute frueh beim Kapitelwechsel kurz die Verbindung.",
        "Suchleiste reagierte nach dem Oeffnen mehrere Sekunden lang traege.",
    ]
    neg_and = [
        "Auf Android stoppte die Wiedergabe zweimal bei gesperrtem Bildschirm.",
        "Offline-Paket liess sich im Zug erst nach App-Neustart wieder oeffnen.",
        "Android Auto zeigte heute morgen die aktuelle Buchfolge nicht sofort an.",
        "Synchronisation des Hoerstands hing gestern abend fuer einige Minuten.",
    ]

    def _ver_for_date(d):
        if d < dt.date(2025, 12, 10):
            return "4.12.1"
        if d < dt.date(2026, 2, 20):
            return "4.13.0"
        if d < dt.date(2026, 5, 15):
            return "4.14.2"
        if d < dt.date(2026, 7, 25):
            return "4.15.0"
        return "4.16.1"

    n_rev = 1483
    rev_ids = _make_ids(rng_dist, "RV-", n_rev, 110_000, 990_000)
    with open(os.path.join(target_dir, "app_store_reviews_2026.ndjson"), "w", encoding="utf-8", newline="\n") as f:
        for i in range(n_rev):
            rd = bk_base + dt.timedelta(days=int(rng_dist.integers(0, 362)))
            plat = "iOS" if rng_dist.random() < 0.56 else "Android"
            rating = int(rng_dist.choice([1, 2, 3, 4, 5], p=[0.05, 0.07, 0.14, 0.31, 0.43]))
            if rating >= 4:
                pool = pos_ios if plat == "iOS" else pos_and
            elif rating == 3:
                pool = mid_all
            else:
                pool = neg_ios if plat == "iOS" else neg_and
            obj = {
                "review_id": rev_ids[i],
                "review_date": rd.isoformat(),
                "store_platform": plat,
                "app_version": _ver_for_date(rd),
                "star_rating": rating,
                "locale": "de_AT",
                "comment_excerpt": pool[int(rng_dist.integers(0, len(pool)))],
            }
            f.write(json.dumps(obj, ensure_ascii=True) + "\n")

    # Distractor 3: podcast_ad_sponsorships_2026.json
    sponsors = [
        "Alpenkaffee Roesterei GmbH", "DonauRad Mobilitaet AG", "Bergzeit Outdoor AT",
        "Steiermark Therme Verbund", "WienEnergie Gruenstrom", "Nordbahn Pendler Service",
        "Salzkammergut Naturkosmetik", "Tiroler Hafermuehle", "GrazTech Weiterbildung",
        "Oesterreichische Buchwoche", "Kremser Weingut Genossenschaft", "Vorarlberg Holzbau",
    ]
    camp_ids = _make_ids(rng_dist, "PAD-26-", len(sponsors), 205, 980)
    campaigns = []
    for i, sp in enumerate(sponsors):
        m_start = MONTHS_12[int(rng_dist.integers(0, 10))]
        impr_k = round(float(rng_dist.uniform(42.0, 185.0)), 1)
        cpm = round(float(rng_dist.uniform(19.5, 31.8)), 2)
        fill = round(float(rng_dist.uniform(0.68, 0.93)), 3)
        campaigns.append({
            "campaign_id": camp_ids[i],
            "sponsor_name": sp,
            "flight_start_month": m_start,
            "delivered_impressions_k": impr_k,
            "net_cpm_eur": cpm,
            "inventory_fill_rate": fill,
            "recognized_ad_revenue_eur": round(impr_k * cpm, 2),
        })
    with open(os.path.join(target_dir, "podcast_ad_sponsorships_2026.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({
            "fiscal_year": "FY2026",
            "currency": "EUR",
            "as_of_date": AS_OF,
            "feed_group": "Original_Studio_AdSupported",
            "campaigns": campaigns,
        }, f, indent=2)
        f.write("\n")

    # ------------------------------------------------------------------
    # 8. Distinct Realistic Weekday Mtimes (<= 2026-09-30) & Deterministic Zip
    # ------------------------------------------------------------------
    stamps = {
        "publisher_licensing_agreement.pdf": dt.datetime(2025, 3, 14, 14, 18, 0, tzinfo=dt.timezone.utc),
        "imprint_transfers_2026.tsv": dt.datetime(2026, 3, 27, 13, 44, 12, tzinfo=dt.timezone.utc),
        "wallet_rollover_addendum.txt": dt.datetime(2026, 9, 24, 10, 26, 40, tzinfo=dt.timezone.utc),
        "catalog_titles.csv": dt.datetime(2026, 9, 29, 7, 18, 22, tzinfo=dt.timezone.utc),
        "subscribers_2025_2026.csv": dt.datetime(2026, 9, 29, 8, 41, 50, tzinfo=dt.timezone.utc),
        "home_shelf_layouts_2026.tsv": dt.datetime(2026, 9, 29, 11, 15, 34, tzinfo=dt.timezone.utc),
        "voice_narrator_bookings_2026.tsv": dt.datetime(2026, 9, 29, 13, 52, 8, tzinfo=dt.timezone.utc),
        "podcast_ad_sponsorships_2026.json": dt.datetime(2026, 9, 29, 15, 19, 44, tzinfo=dt.timezone.utc),
        "app_store_reviews_2026.ndjson": dt.datetime(2026, 9, 30, 6, 48, 16, tzinfo=dt.timezone.utc),
        "publisher_royalty_statements_2025_2026.csv": dt.datetime(2026, 9, 30, 8, 23, 52, tzinfo=dt.timezone.utc),
        "home_shelf_slot_metrics_2026.csv": dt.datetime(2026, 9, 30, 9, 37, 28, tzinfo=dt.timezone.utc),
        "credit_wallet_monthly_2024_2026.csv": dt.datetime(2026, 9, 30, 10, 54, 14, tzinfo=dt.timezone.utc),
        "catalog_entitlement_log_2024_2026.csv": dt.datetime(2026, 9, 30, 12, 11, 36, tzinfo=dt.timezone.utc),
        "listening_sessions_2025_2026.csv": dt.datetime(2026, 9, 30, 13, 46, 58, tzinfo=dt.timezone.utc),
        "fy2027_product_proposals_email.txt": dt.datetime(2026, 9, 30, 16, 45, 12, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(target_dir, stamps)
    zip_path = os.path.join(out_root, "target.zip")
    postprocess.zip_folder(target_dir, zip_path, zone="Europe/Vienna")

    return {
        "target_dir": target_dir,
        "zip_path": zip_path,
        "file_count": len(stamps),
        "files": sorted(stamps.keys()),
        "rows": {
            "listening_sessions_2025_2026.csv": total_sess_rows,
            "listening_sessions_duplicates": dup_rows_written,
            "listening_sessions_skips_lt30s": skip_rows_written,
            "home_shelf_slot_metrics_2026.csv": len(shelf_rows),
            "credit_wallet_monthly_2024_2026.csv": n_std * 24,
            "catalog_entitlement_log_2024_2026.csv": ent_rows_written,
            "subscribers_2025_2026.csv": n_users,
            "catalog_titles.csv": n_titles,
            "imprint_transfers_2026.tsv": len(TRANSFERRED_IMPRINTS),
            "publisher_royalty_statements_2025_2026.csv": len(stmt_rows),
            "home_shelf_layouts_2026.tsv": len(core.SHELF_TEMPLATES) + 3,
            "voice_narrator_bookings_2026.tsv": n_bk,
            "app_store_reviews_2026.ndjson": n_rev,
            "podcast_ad_sponsorships_2026.json": len(campaigns),
        },
        "world": world,
    }


if __name__ == "__main__":
    out_dir = os.path.abspath(os.path.join(HERE, ".."))
    res = build_pack(out_dir)
    print("Built %d files -> %s" % (res["file_count"], res["zip_path"]))
    for k, v in res["rows"].items():
        print("  %-44s %d" % (k, v))
