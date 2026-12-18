#!/usr/bin/env python3
"""Stage 3 governing document and operational correspondence writer for task4 v20.

Writes two leak-free, zero-contest documents into task4/target/:
  1. kmdn_fy2027_capital_charter.txt         (pins all business WHAT definitions including 32m tariff window & rebate netting)
  2. consortium_ops_correspondence_2026.html (2-voice operational intranet correspondence)
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"

CHARTER_TEXT = """\
KANSAI MOLECULAR DIAGNOSTICS AND BIOBANK CONSORTIUM (KMDN)
FY2027 FLAGSHIP MOLECULAR-ASSAY CAPITAL CHARTER
Document Reference: KMDN-CAP-2027-01
Effective As-Of Date: 2026-12-04
Issued By: Capital Planning and Consortium Laboratory Operations Committee
Approving Officers: Kenji Takahashi (Director, Capital Planning); Haruka Fujimoto (Head, Laboratory Operations)

================================================================================
SECTION 1. PLANNING HORIZON AND CONSORTIUM SCOPE
================================================================================
1.1 This charter governs the single-facility FY2027 capital appropriation for
    the KMDN flagship automated molecular-assay core installation.
1.2 Planning fiscal year: FY2027 (2027-04-01 through 2028-03-31).
1.3 Reporting currency: Japanese Yen (JPY).
1.4 Reporting cut-off (as-of date): 2026-12-04. Completed historical operating
    records span 32 Japanese calendar months from 2024-04 through 2026-11.
1.5 Eligible host sites comprise the 11 KMDN member laboratories operating across
    Osaka, Kyoto, Hyogo, Nara, Shiga, and Wakayama prefectures:
    Kobe-Chuo, Osaka-Kita, Kyoto-Sakyo, Nara-Kashihara, Sakai-Minami, Toyonaka,
    Wakayama, Nishinomiya, Otsu-Shiga, Himeji, and Amagasaki.

================================================================================
SECTION 2. CAPITAL CEILING, RANKING METRIC, AND AWARD RULE
================================================================================
2.1 Single-Facility Capital Ceiling: Total turnkey installation expenditure is
    capped at JPY 250.0 million (K_i <= 250.0).
2.2 Complete Capital Basis: Turnkey supplier quotes in the FY2027 consortium
    equipment quotation schedule encompass all FY2027 installation costs
    (automated liquid handling, thermocycler modules, laboratory information
    system integration, cleanroom fit-out, and validation) and constitute the
    sole capital cost basis for this appropriation.
2.3 Priority Yield Formula: Each eligible laboratory i is evaluated on avoided
    FY2027 external reference-laboratory outsourcing expenditure per JPY 100
    million of turnkey capital:

        Avoided Spend_i (JPY M) = max(0, D_{i,2027} - C_{i,2027}) * u_{i,2027} / 1,000,000
        Priority Yield_i        = 100 * Avoided Spend_i / K_i

    where:
        D_{i,2027} = forecasted FY2027 annual organic specimen demand at site i
        C_{i,2027} = forecasted FY2027 annual in-house effective screening
                     capacity at site i
        u_{i,2027} = forecasted mid-FY2027 net marginal outsourcing spread
                     (JPY per specimen) at site i
        K_i        = turnkey installation quote (JPY millions) at site i.
2.4 Award Selection and Tie-Break: One full-quote facility award is committed
    for FY2027 to the eligible laboratory (K_i <= 250.0) with the highest
    Priority Yield. In the event of an exact tie in Priority Yield, preference
    goes first to the lower turnkey capital quote K_i and second to alphabetical
    laboratory name.

================================================================================
SECTION 3. FORECAST DEFINITIONS (BUSINESS BASIS)
================================================================================
3.1 Organic Specimen Demand (D_{i,2027}):
    (a) Catchment Attribution Basis: Organic demand measures specimens
        originating from each laboratory's municipal catchment prior to
        temporary inter-laboratory overflow balancing. Inter-laboratory courier
        overflow dispatches (including multi-hop relay legs) are credited back
        to the originating member laboratory and subtracted from the temporary
        receiving laboratory for the corresponding municipal district and
        calendar month.
    (b) Prefectural FY2027 Referral Commitments: Confirmed annual FY2027
        prefectural health-bureau specimen volume commitments by municipal
        district and clinical service tier (Tertiary Oncology & Transplant,
        Regional Acute Inpatient, and Community Outpatient) are recorded in the
        FY2027 prefectural referral commitments register. Each site's FY2027
        organic demand allocates those district-tier referral commitments
        according to its historical catchment routing across the 32-month
        operating panel (2024-04 through 2026-11).
    (c) Trailing-12-Month Baseline Diagnostics: Baseline site-level clinical
        service-tier shares are evaluated over the trailing 12 completed
        calendar months (2025-12 through 2026-11).

3.2 Net Marginal Outsourcing Spread (u_{i,2027}):
    (a) Effective Net Tariff and Spread Basis: External reference-laboratory
        billing is evaluated net of monthly retrospective vendor volume-rebate
        credit adjustments (gross billed assay charges plus rebate credit memos
        divided by billed specimens for each laboratory, assay, and month). Net
        marginal outsourcing spread equals effective net external tariff minus
        internal in-house reagent cost per specimen.
    (b) Realized Spread Base: Specimen-weighted average realized net marginal
        spread across all billed external assays at laboratory i over FY2026
        year-to-date (2026-04 through 2026-11), net of vendor rebate credits.
    (c) Constant-Quality Growth Window and Compounding Horizon: Realized FY2026
        YTD net spread compounds forward by 14 months (14/12 years, from the
        FY2026 YTD midpoint to mid-FY2027) at laboratory i's constant-quality
        annualized effective net tariff growth rate measured across the full
        32-month historical billing ledger (2024-04 through 2026-11) covering
        all active, entering, and discontinued molecular assays in the catalog.

3.3 In-House Effective Screening Capacity (C_{i,2027}):
    (a) Physical Reaction-Well Budget: Each site's FY2027 annual PCR
        reaction-well ceiling is set in the FY2027 consortium equipment
        quotation schedule.
    (b) Two-Stage Dorfman Pooled Screening Workflow: Under KMDN clinical
        protocol, arriving specimens are grouped into Stage-1 pools up to a
        maximum pool size of 12 specimens per reaction well. Whenever a Stage-1
        pool screens positive, every specimen in that pool undergoes individual
        Stage-2 confirmation (consuming k additional reaction wells).
    (c) Accession Triage Assignment: Incoming specimens carry pre-test clinical
        accession attributes (patient age in years, hospital ward acuity score,
        regional influenza-like illness index, and urgent triage priority flag)
        prior to pipetting. Automated liquid handlers allocate specimens across
        Stage-1 pool sizes (1 to 12) using these pre-test accession attributes
        to maximize expected annual specimen throughput per reaction well under
        each site's clinical case-mix and observed physical screening assay
        behavior.

================================================================================
SECTION 4. DATA CUT AND RECORD CONVENTIONS
================================================================================
4.1 Restated Snapshot Resolution: Monthly intake batches and inter-laboratory
    courier logs contain preliminary and final monthly pulls. For any duplicate
    batch or courier trip key, the record carrying the latest extraction date
    states the final settled specimen count.
4.2 Prefectural Character Alignment: Regional hospital accession feeds
    occasionally emit full-width Roman prefecture abbreviations inside
    prefecture and municipal district identifiers; standard character alignment
    reconciles identifiers across prefectural extracts.
4.3 Clinic Consolidations: Eighteen municipal clinic mergers completed during
    FY2025 are documented in the prefectural clinic consolidation register,
    linking merged legacy clinic identifiers to surviving clinic records and
    clinical service tiers within each municipal district.

================================================================================
SECTION 5. REQUIRED PROCUREMENT DELIVERABLES
================================================================================
5.1 kansai_fy2027_lab_slate.csv:
    Priority-ranked table covering all 11 member laboratories ordered by
    descending Priority Yield, reporting rank, laboratory name, prefecture,
    turnkey capex (JPY millions), FY2027 organic demand, FY2027 effective
    capacity, FY2027 overflow specimens, mid-FY2027 net outsourcing spread
    (JPY per specimen), FY2027 avoided outsourcing spend (JPY millions),
    Priority Yield (JPY millions avoided per JPY 100 million capex), award
    decision (AWARDED for the selected flagship host; NOT_AWARDED for all other
    sites), and supporting site-level forecast diagnostics.
5.2 kansai_fy2027_capital_brief.pptx:
    Executive procurement slide deck opening on the selected FY2027 flagship
    host laboratory and presenting the 11-site ranking, demand, outsourcing
    tariff, and screening capacity evidence supporting the capital award.
"""

CORRESPONDENCE_HTML = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>KMDN Intranet Archive - FY2027 Capital Planning Operational Correspondence</title>
<style>
  body { font-family: "Segoe UI", Arial, sans-serif; color: #1f2937; margin: 32px auto; max-width: 860px; line-height: 1.55; background: #f8fafc; }
  header { border-bottom: 2px solid #0f3d5e; padding-bottom: 12px; margin-bottom: 24px; }
  h1 { font-size: 20px; color: #0f3d5e; margin: 0 0 4px 0; }
  .subtitle { font-size: 13px; color: #475569; margin: 0; }
  article.msg { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 4px; padding: 18px 22px; margin-bottom: 18px; }
  .meta { font-size: 13px; color: #334155; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 12px; }
  .meta strong { color: #0f172a; }
  p { margin: 0 0 10px 0; font-size: 14px; }
  footer { font-size: 12px; color: #64748b; margin-top: 24px; border-top: 1px solid #cbd5e1; padding-top: 10px; }
</style>
</head>
<body>
<header>
  <h1>Kansai Molecular Diagnostics and Biobank Consortium (KMDN)</h1>
  <p class="subtitle">Intranet Operations Correspondence Archive | Folder: FY2027-CAPEX-PREP | Exported: 2026-12-04</p>
</header>

<article class="msg">
  <div class="meta">
    <strong>From:</strong> Haruka Fujimoto &lt;h.fujimoto@kmdn-consortium.jp&gt;<br>
    <strong>To:</strong> Kenji Takahashi &lt;k.takahashi@kmdn-consortium.jp&gt;<br>
    <strong>Date:</strong> 2026-11-18 14:22 JST<br>
    <strong>Subject:</strong> FY2024-FY2026 accession feeds, clinic consolidations, and courier relay logs
  </div>
  <p>Kenji,</p>
  <p>Operations has finished staging the 32-month accession and courier archives through the November close. Three routine staging items turned up across the prefectural feeds:</p>
  <p>First, legacy hospital LIS terminals across all six Kansai prefectures still emit full-width Roman prefecture prefixes on roughly 6% of weekly intake batches, affecting both prefecture abbreviations and municipal district prefixes. Preliminary month-end pulls also remain in the archive alongside settled post-close extracts.</p>
  <p>Second, prefectural health bureaus completed 18 municipal clinic consolidations across FY2025 (April 2025 through March 2026). Pre-merger rows from archived legacy clinic codes export without a clinical service-tier tag and link back to their surviving clinic tier through the FY2025 clinic consolidation register.</p>
  <p>Third, winter respiratory surges and preventive maintenance triggered multi-hop inter-laboratory courier balancing across Kansai corridors, including secondary relay legs when intermediate labs reached capacity. All cold-chain dispatches are logged by originating site, receiving site, and municipal district in the courier archive.</p>
  <p>Best regards,<br>Haruka Fujimoto<br>Head, Consortium Laboratory Operations</p>
</article>

<article class="msg">
  <div class="meta">
    <strong>From:</strong> Kenji Takahashi &lt;k.takahashi@kmdn-consortium.jp&gt;<br>
    <strong>To:</strong> Haruka Fujimoto &lt;h.fujimoto@kmdn-consortium.jp&gt;<br>
    <strong>Date:</strong> 2026-11-26 10:47 JST<br>
    <strong>Subject:</strong> Re: FY2024-FY2026 accession feeds, vendor rebate settlements, and FY2027 quotes
  </div>
  <p>Haruka,</p>
  <p>Thank you for assembling the accession and courier extracts. Finance has posted the external reference-laboratory billing ledger covering all four consortium vendors (Kansai BioReference Co., Naniwa Clinical Genomics K.K., Setouchi Molecular Reference Lab, and Biwako Precision Pathology) alongside the 24-assay molecular catalog.</p>
  <p>Over the 32-month ledger, vendor contracts combine periodic promotional pricing campaigns with monthly retrospective volume-rebate credit memos posted at month-end alongside gross assay invoices. Catalog composition also evolved as six targeted NGS and multiplex panels came online across late FY2024 and FY2025 while four legacy single-plex assays were discontinued during FY2025-FY2026.</p>
  <p>Turnkey FY2027 supplier equipment quotes are now finalized together with each facility's annual PCR reaction-well budget. We will issue the FY2027 Capital Charter on 2026-12-04 once prefectural health bureaus confirm the FY2027 district referral commitments register.</p>
  <p>Regards,<br>Kenji Takahashi<br>Director, Capital Planning</p>
</article>

<article class="msg">
  <div class="meta">
    <strong>From:</strong> Haruka Fujimoto &lt;h.fujimoto@kmdn-consortium.jp&gt;<br>
    <strong>To:</strong> Kenji Takahashi &lt;k.takahashi@kmdn-consortium.jp&gt;<br>
    <strong>Date:</strong> 2026-12-03 16:08 JST<br>
    <strong>Subject:</strong> Stage-1 PCR screening archive ready for charter release
  </div>
  <p>Kenji,</p>
  <p>The analyzer screening batch archive is staged for charter release tomorrow. All 11 member laboratories operate a common consortium Stage-1 PCR reagent chemistry across pooled screening batches. Under hospital privacy policy, individual Stage-2 confirmatory outcomes remain inside local clinical medical records and are omitted from the consortium archive; the export contains Stage-1 pool screening flags and accession clinical triage fields recorded prior to pipetting.</p>
  <p>Facilities also uploaded the remaining FY2025-FY2026 laboratory operations archive files into the shared folder ahead of the December committee review.</p>
  <p>Best,<br>Haruka</p>
</article>

<footer>
  Kansai Molecular Diagnostics and Biobank Consortium | Internal Archive Copy (As-Of 2026-12-04)
</footer>
</body>
</html>
"""


def build_docs(target_dir=None):
    out_dir = Path(target_dir) if target_dir is not None else TARGET_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "kmdn_fy2027_capital_charter.txt").write_text(CHARTER_TEXT, encoding="utf-8")
    (out_dir / "consortium_ops_correspondence_2026.html").write_text(CORRESPONDENCE_HTML, encoding="utf-8")
    print(f"docs.py built 2 governing/correspondence documents in {out_dir}")


if __name__ == "__main__":
    build_docs()
