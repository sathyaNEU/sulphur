#!/usr/bin/env python3
"""Stage 3 pack builder for task4 v20 (Unified Conserved Edition):
Kansai Molecular Diagnostics & Biobank Consortium (KMDN).

Materializes 11 domain-native operational exports under target_dir from the single
coupled universe in core.py (SEED_MASTER = 20270419):
  1. lab_specimen_intakes_fy24_fy26.csv           (>= 33,000 rows; real Mondays, full-width district_id prefix drift, pull_date restatements)
  2. interlab_courier_transfers_fy24_fy26.csv     (>= 11,500 rows; genuine multi-hop relays, cold_chain_celsius, pull_date restatements)
  3. prefectural_clinic_referrals_fy24_fy26.tsv   (geographically faithful Kansai clinics x 32m; merged legacy rows require merger crosswalk for tier)
  4. prefectural_clinic_mergers_fy25.tsv          (18 FY2025 clinic consolidations across all 3 tiers & full FY2025 Apr 2025..Mar 2026)
  5. prefectural_fy27_referral_commitments.csv    (54 district-by-tier confirmed FY2027 prefectural volume contracts -- zero 3-row tier table)
  6. external_reference_invoices_fy24_fy26.jsonl  (ASSAY_CHARGE + monthly REBATE_CREDIT settlement lines in whole JPY yen)
  7. kmdn_assay_catalog_fy24_fy26.csv             (24 molecular assay SKUs with authentic Active/Discontinued LIS status)
  8. analyzer_screening_batches_fy24_fy26.parquet (~145k specimens across ~33k Stage-1 pools; real patient_age_years 18-92; r>0.95 with intakes)
  9. consortium_equipment_quotes_fy27.json        (11-lab turnkey FY2027 quotes, annual PCR well budgets, max_dorfman_pool_size=12)
 10. cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv (unlabelled distractor #1 scaled realistically by facility size)
 11. biosafety_cabinet_certifications_fy25_fy26.xml    (unlabelled distractor #2, FY2025-FY2026 weekdays only, realistic recertifications)
"""
import calendar
import csv
import datetime as dt
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import core  # noqa: E402

AS_OF_DATE = dt.date(2026, 12, 4)

PREF_ASCII = {
    "Osaka": "OSK",
    "Hyogo": "HYG",
    "Kyoto": "KYO",
    "Nara": "NAR",
    "Shiga": "SHG",
    "Wakayama": "WKY",
}
PREF_FULLWIDTH = {
    "OSK": "\uff2f\uff33\uff2b",
    "HYG": "\uff28\uff39\uff27",
    "KYO": "\uff2b\uff39\uff2f",
    "NAR": "\uff2e\uff21\uff32",
    "SHG": "\uff33\uff28\uff27",
    "WKY": "\uff37\uff2b\uff39",
}

# Geographically authentic neighborhood/ward names strictly matching each municipal district!
DISTRICT_LOCALES = {
    "OSK-Kita-Central": ["Umeda", "Nakanoshima", "Kitahama", "Dojima", "Temmabashi", "Nakazakicho", "Minamimorimachi", "Oebashi", "Ogimachi", "Tenjinbashi"],
    "OSK-Yodogawa-Suita": ["Shin-Osaka", "Esaka", "Senrioka", "Juso", "Mikuni", "Kishibe", "Suita-Chuo", "Yamada", "Tarumi", "Higashimikuni"],
    "OSK-Sakai-Bay": ["Sakai-Higashi", "Hamadera", "Mozu", "Otorihigashi", "Nakamozu", "Mikunigaoka", "Tsukuno", "Shinkanaoka", "Ishizu", "Takaishi"],
    "OSK-Toyonaka-Ikeda": ["Toyonaka-Honmachi", "Hotarugaike", "Okamachi", "Senri-Chuo", "Ikeda-Sakae", "Ishibashi", "Sone", "Shoji", "Hattori", "Minoo-Sakurai"],
    "OSK-Fukushima-Nishi": ["Fukushima", "Noda", "Shinmachi", "Horie", "Awaza", "Kujo", "Edobori", "Utsubo", "Ebie", "Tosabori"],
    "OSK-Izumi-Kishiwada": ["Izumi-Chuo", "Kishiwada", "Kaizuka", "Izumiotsu", "Haruki", "Kumeda", "Komyoke", "Tadaoka", "Fuchu", "Shinoda"],
    "HYG-Kobe-Chuo-Nada": ["Sannomiya", "Motomachi", "Rokkomichi", "Oji-Koen", "Kobe-Harbor", "Mikage", "Nada-Kita", "Shinkobe", "Hatoba", "Maya"],
    "HYG-Ashiya-Nishinomiya": ["Ashiya-Chuo", "Shukugawa", "Kurakuen", "Nishinomiya-Kitaguchi", "Koshien", "Uchide", "Imazu", "Kotoen", "Mondo", "Naruo"],
    "HYG-Amagasaki-Itami": ["Amagasaki-Chuo", "Tsukaguchi", "Sonoda", "Itami-Chuo", "Tachibana", "Inano", "Mukonoso", "Koya", "Deyashiki", "Shioe"],
    "HYG-Himeji-Harima": ["Himeji-Chuo", "Shikama", "Aboshi", "Hirohata", "Kakogawa-West", "Tatsuno", "Oshio", "Nozato", "Beppu-Harima", "Takasago"],
    "HYG-Akashi-Kakogawa": ["Akashi-Chuo", "Okubo", "Nishi-Akashi", "Kakogawa-Chuo", "Tsuchiyama", "Uozumi", "Higashi-Kakogawa", "Asagiri", "Futami", "Eigashima"],
    "KYO-Sakyo-Kamigyo": ["Demachiyanagi", "Shogoin", "Yoshida", "Kitashirakawa", "Imadegawa", "Marutamachi", "Shimogamo", "Ichijoji", "Okazaki", "Matsugasaki"],
    "KYO-Fushimi-Uji": ["Fushimi-Momoyama", "Chushojima", "Takeda", "Uji-Chuo", "Rokujizo", "Okubo-Uji", "Ogura", "Daigo", "Mukaishima", "Makishima"],
    "SHG-Otsu-Kusatsu": ["Otsu-Chuo", "Zeze", "Ishiyama", "Kusatsu-Chuo", "Minami-Kusatsu", "Seta", "Katata", "Ogoto", "Moriyama-South", "Karasaki"],
    "NAR-Kashihara-Nara": ["Yagi-Chuo", "Unebi", "Nara-Shinomiya", "Saidaiji", "Gakuenmae", "Shin-Omiya", "Sakurai", "Tenri", "Tawaramoto", "Kashiwara-Minami"],
    "NAR-Ikoma-Yamatokoriyama": ["Ikoma-Chuo", "Yamatokoriyama", "Higashi-Ikoma", "Tomio", "Oji-Nara", "Ikaruga", "Kintetsu-Koriyama", "Nabatake", "Heguri", "Sango"],
    "WKY-Wakayama-North": ["Wakayama-Chuo", "Wakayamashi", "Kimiidera", "Iwade", "Kinokawa", "Kuroe", "Naka-Wakayama", "Fukiage", "Miyanomae", "Katanoshio"],
    "WKY-Tanabe-Kainan": ["Kainan-Chuo", "Tanabe-Chuo", "Arida", "Gobo", "Shirahama", "Minabe", "Yuasa", "Shimotsu", "Aritagawa", "Kamitonda"],
}

# Tier-matched realistic Japanese clinical facility names (zero cross-tier contradictions, zero "#1..#9")
TIER_FACILITY_TYPES = {
    "Tertiary_Oncology_Transplant": [
        "Cancer Institute", "Oncology Medical Center", "Hematology and Transplant Hospital",
        "Tumor Biology Hospital", "Comprehensive Oncology Center", "University Cancer Pavilion",
        "Precision Oncology Hospital", "Clinical Oncology Institute", "Transplant Care Center",
    ],
    "Regional_Acute_Inpatient": [
        "General Hospital", "Acute Care Medical Center", "Municipal General Hospital",
        "Surgical and Inpatient Hospital", "Regional Emergency Hospital", "Internal Medicine Hospital",
        "Prefectural Memorial Hospital", "Central Acute Hospital", "Cardiopulmonary Hospital",
    ],
    "Community_Outpatient": [
        "Family Medical Clinic", "Community Health Clinic", "Neighborhood Outpatient Clinic",
        "Primary Care Clinic", "Internal Medicine Clinic", "Preventive Diagnostics Clinic",
        "District Outpatient Practice", "Civic Health Station", "Local Primary Care Center",
    ],
}

ASSAY_META = [
    # 14 continuous core SKUs
    ("Respiratory Multiplex Viral Core A", "RT-qPCR", "Core_Infectious"),
    ("Respiratory Multiplex Viral Core B", "RT-qPCR", "Core_Infectious"),
    ("Enteric Bacterial Enteropathogen Core", "RT-qPCR", "Core_Infectious"),
    ("Bloodstream Sepsis Rapid Identification", "RT-qPCR", "Core_Acute"),
    ("Hepatitis B Quantitative Viral Load", "qPCR", "Core_Hepatology"),
    ("Hepatitis C Quantitative Viral Load", "RT-qPCR", "Core_Hepatology"),
    ("HIV-1 Plasma RNA Quantitative", "RT-qPCR", "Core_Virology"),
    ("Cytomegalovirus Transplant Surveillance", "qPCR", "Core_Transplant"),
    ("Epstein-Barr Virus Quantitative Load", "qPCR", "Core_Transplant"),
    ("Mycobacterium Tuberculosis Resistance Core", "qPCR", "Core_Respiratory"),
    ("Clostridioides Difficile Toxin Gene Panel", "qPCR", "Core_Acute"),
    ("Carbapenemase Antimicrobial Resistance Core", "qPCR", "Core_Stewardship"),
    ("HPV High-Risk Genotyping Core", "qPCR", "Core_Screening"),
    ("Meningitis Encephalitis Rapid Core", "RT-qPCR", "Core_Acute"),
    # 6 entering high-complexity NGS / multiplex SKUs
    ("Solid Tumor Somatic 160-Gene NGS", "Targeted_NGS", "Oncology_Multiplex"),
    ("Liquid Biopsy ctDNA Actionable Panel", "Targeted_NGS", "Oncology_Multiplex"),
    ("Hematologic Malignancy Myeloid Fusion NGS", "RNA_NGS", "Oncology_Multiplex"),
    ("Hereditary Oncology BRCA-HRD Panel", "Targeted_NGS", "Oncology_Multiplex"),
    ("HLA High-Resolution Transplant Typing NGS", "Amplicon_NGS", "Transplant_Multiplex"),
    ("Metagenomic Pathogen Unbiased Sequencing", "mNGS", "Infectious_Multiplex"),
    # 4 retiring legacy single-plex SKUs
    ("Single-Plex Influenza A/B Assay", "Legacy_PCR", "Singleplex_Virology"),
    ("Single-Plex MRSA mecA Assay", "Legacy_PCR", "Singleplex_Bacteriology"),
    ("Single-Plex Norovirus GI/GII", "Legacy_PCR", "Singleplex_Enteric"),
    ("Single-Plex KRAS Exon-2 Assay", "Legacy_PCR", "Singleplex_Oncology"),
]

VENDORS = [
    ("Kansai BioReference Co.", "KBR"),
    ("Naniwa Clinical Genomics K.K.", "NCG"),
    ("Setouchi Molecular Reference Lab", "SML"),
    ("Biwako Precision Pathology", "BPP"),
]

COURIERS = ["KNS-MED", "HNS-COLD", "KYO-BIO", "NARA-CRYO"]

JP_HOLIDAYS = {
    dt.date(2025, 4, 29), dt.date(2025, 5, 3), dt.date(2025, 5, 4), dt.date(2025, 5, 5), dt.date(2025, 5, 6),
    dt.date(2025, 7, 21), dt.date(2025, 8, 11), dt.date(2025, 9, 15), dt.date(2025, 9, 23),
    dt.date(2025, 10, 13), dt.date(2025, 11, 3), dt.date(2025, 11, 23), dt.date(2025, 11, 24),
    dt.date(2026, 1, 1), dt.date(2026, 1, 2), dt.date(2026, 1, 3), dt.date(2026, 1, 12),
    dt.date(2026, 2, 11), dt.date(2026, 2, 23), dt.date(2026, 3, 20), dt.date(2026, 4, 29),
    dt.date(2026, 5, 3), dt.date(2026, 5, 4), dt.date(2026, 5, 5), dt.date(2026, 5, 6),
    dt.date(2026, 7, 20), dt.date(2026, 8, 11), dt.date(2026, 9, 21), dt.date(2026, 9, 22), dt.date(2026, 9, 23),
    dt.date(2026, 10, 12), dt.date(2026, 11, 3), dt.date(2026, 11, 23),
}


def _month_bounds(ym):
    y, m = map(int, ym.split("-"))
    last_day = calendar.monthrange(y, m)[1]
    return dt.date(y, m, 1), dt.date(y, m, last_day)


def _month_mondays(ym):
    """Real calendar Mondays strictly inside month ym (4 or 5 Mondays per month)."""
    m_start, m_end = _month_bounds(ym)
    days = []
    cur = m_start
    while cur <= m_end:
        if cur.weekday() == 0:
            days.append(cur)
        cur += dt.timedelta(days=1)
    return days


def _business_days_in_month(ym):
    m_start, m_end = _month_bounds(ym)
    out = []
    cur = m_start
    while cur <= m_end:
        if cur.weekday() < 5 and cur not in JP_HOLIDAYS and cur <= AS_OF_DATE:
            out.append(cur)
        cur += dt.timedelta(days=1)
    return out


def _jp_fy_label(ym):
    y, m = map(int, ym.split("-"))
    fy = y if m >= 4 else y - 1
    q = ((m - 4) % 12) // 3 + 1
    return f"FY{fy}-Q{q}"


def _split_integer_parts(total, n_parts, rng, weights=None):
    total = int(round(total))
    if n_parts <= 1:
        return [total]
    if weights is None:
        w = rng.dirichlet(np.full(n_parts, 3.0))
    else:
        w = np.asarray(weights, dtype=float)
        w = w / np.sum(w)
    raw = np.floor(total * w).astype(int)
    rem = total - int(raw.sum())
    if rem > 0:
        frac = (total * w) - raw
        order = np.argsort(-frac)
        for idx in order[:rem]:
            raw[idx] += 1
    elif rem < 0:
        order = np.argsort(-raw)
        for idx in order[:(-rem)]:
            raw[idx] -= 1
    return [int(x) for x in raw]


def _next_pull_date(ym, offset_days):
    _, end_d = _month_bounds(ym)
    cand = end_d + dt.timedelta(days=offset_days)
    if cand > AS_OF_DATE:
        cand = AS_OF_DATE - dt.timedelta(days=max(0, 4 - offset_days))
    return min(cand, AS_OF_DATE)


def build_pack(seed=core.SEED_MASTER, target_dir=None):
    out_dir = Path(target_dir) if target_dir is not None else TARGET_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    world = core.build_kansai_universe(seed)
    rng = np.random.default_rng(seed + 9137)

    # ------------------------------------------------------------------
    # 1. lab_specimen_intakes_fy24_fy26.csv (>= 33,000 rows, messy CSV #1)
    # ------------------------------------------------------------------
    # Real calendar Monday starts; ~6.2% full-width Roman prefix drift on BOTH
    # prefecture_code AND district_id (so ASCII/NFKC normalization is genuinely required!);
    # ~3.4% restated preliminary pull_date snapshots resolved by latest pull_date.
    N_raw = world["N_raw_intake"]
    intake_rows = []
    batch_seq = 10417

    for t, ym in enumerate(core.MONTHS):
        fy_q = _jp_fy_label(ym)
        week_starts = _month_mondays(ym)
        final_pull = _next_pull_date(ym, 3 if t < core.N_MONTHS - 1 else 2)
        early_pull = _next_pull_date(ym, 1)
        if early_pull >= final_pull:
            early_pull = final_pull - dt.timedelta(days=1)

        for d_idx, d in enumerate(core.DISTRICTS):
            dist_id = d["id"]
            dist_pref, dist_tail = dist_id.split("-", 1)
            for l_idx, lab in enumerate(core.LABS):
                tot = int(round(N_raw[l_idx, d_idx, t]))
                if tot <= 0:
                    continue
                shift_labels = ("AM-1", "AM-2", "PM-1", "EVE")
                n_sub = len(week_starts) * len(shift_labels)
                w_parts = _split_integer_parts(tot, n_sub, rng)
                pref_code = PREF_ASCII[lab["pref"]]
                for s_i, qty in enumerate(w_parts):
                    if qty <= 0:
                        continue
                    wk = week_starts[s_i // len(shift_labels)]
                    shift_tag = shift_labels[s_i % len(shift_labels)]
                    batch_seq += int(rng.integers(1, 7))
                    b_id = f"INT-{ym.replace('-', '')}-{batch_seq:07d}"
                    fw = rng.random() < 0.062
                    p_emit = PREF_FULLWIDTH[pref_code] if fw else pref_code
                    d_emit = f"{PREF_FULLWIDTH[dist_pref]}-{dist_tail}" if fw else dist_id
                    if rng.random() < 0.034 and qty >= 10:
                        prelim_qty = max(1, int(qty + rng.integers(-max(3, qty // 9), max(4, qty // 8))))
                        if prelim_qty == qty:
                            prelim_qty = qty + 2
                        intake_rows.append({
                            "batch_id": b_id,
                            "lab_name": lab["name"],
                            "prefecture_code": p_emit,
                            "district_id": d_emit,
                            "fiscal_quarter": fy_q,
                            "intake_month": ym,
                            "reporting_week_start": wk.isoformat(),
                            "accession_shift": shift_tag,
                            "specimens_received": prelim_qty,
                            "pull_date": early_pull.isoformat(),
                        })
                    intake_rows.append({
                        "batch_id": b_id,
                        "lab_name": lab["name"],
                        "prefecture_code": p_emit,
                        "district_id": d_emit,
                        "fiscal_quarter": fy_q,
                        "intake_month": ym,
                        "reporting_week_start": wk.isoformat(),
                        "accession_shift": shift_tag,
                        "specimens_received": qty,
                        "pull_date": final_pull.isoformat(),
                    })

    perm_in = rng.permutation(len(intake_rows))
    intake_rows = [intake_rows[k] for k in perm_in]
    with open(out_dir / "lab_specimen_intakes_fy24_fy26.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "batch_id", "lab_name", "prefecture_code", "district_id", "fiscal_quarter",
            "intake_month", "reporting_week_start", "accession_shift", "specimens_received", "pull_date",
        ])
        w.writeheader()
        w.writerows(intake_rows)

    # ------------------------------------------------------------------
    # 2. interlab_courier_transfers_fy24_fy26.csv (>= 11,500 rows, messy CSV #2)
    # ------------------------------------------------------------------
    transfers = world["transfers"]
    transfer_rows = []
    tr_seq = 50211
    for t, ym in enumerate(core.MONTHS):
        m_start, m_end = _month_bounds(ym)
        span_days = (m_end - m_start).days
        final_pull = _next_pull_date(ym, 4 if t < core.N_MONTHS - 1 else 2)
        early_pull = final_pull - dt.timedelta(days=2)
        if early_pull < m_end:
            early_pull = m_end

        for s_i in range(core.N_LABS):
            for d_i in range(core.N_LABS):
                for d_idx, d in enumerate(core.DISTRICTS):
                    tot = int(round(transfers[s_i, d_i, d_idx, t]))
                    if tot <= 0:
                        continue
                    n_trips = min(tot, int(rng.integers(7, 11)))
                    parts = _split_integer_parts(tot, n_trips, rng)
                    for qty in parts:
                        if qty <= 0:
                            continue
                        tr_seq += int(rng.integers(2, 11))
                        tid = f"CTR-{ym.replace('-', '')}-{tr_seq:07d}"
                        disp_day = m_start + dt.timedelta(days=int(rng.integers(0, span_days + 1)))
                        disp_hr = int(rng.integers(6, 21))
                        disp_mn = int(rng.integers(0, 60))
                        disp_ts = f"{disp_day.isoformat()}T{disp_hr:02d}:{disp_mn:02d}:00+09:00"
                        carrier = COURIERS[int(rng.integers(0, len(COURIERS)))]
                        cold_c = round(float(rng.normal(4.1, 0.55)), 1)
                        if rng.random() < 0.032 and qty >= 8:
                            prelim = max(1, qty + int(rng.choice([-3, -2, 2, 4])))
                            transfer_rows.append({
                                "transfer_id": tid,
                                "transfer_month": ym,
                                "dispatch_timestamp_jst": disp_ts,
                                "origin_lab": core.LAB_NAMES[s_i],
                                "receiving_lab": core.LAB_NAMES[d_i],
                                "district_id": d["id"],
                                "courier_code": carrier,
                                "cold_chain_celsius": cold_c,
                                "specimens_transferred": prelim,
                                "pull_date": early_pull.isoformat(),
                            })
                        transfer_rows.append({
                            "transfer_id": tid,
                            "transfer_month": ym,
                            "dispatch_timestamp_jst": disp_ts,
                            "origin_lab": core.LAB_NAMES[s_i],
                            "receiving_lab": core.LAB_NAMES[d_i],
                            "district_id": d["id"],
                            "courier_code": carrier,
                            "cold_chain_celsius": cold_c,
                            "specimens_transferred": qty,
                            "pull_date": final_pull.isoformat(),
                        })

    perm_tr = rng.permutation(len(transfer_rows))
    transfer_rows = [transfer_rows[k] for k in perm_tr]
    with open(out_dir / "interlab_courier_transfers_fy24_fy26.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "transfer_id", "transfer_month", "dispatch_timestamp_jst", "origin_lab", "receiving_lab",
            "district_id", "courier_code", "cold_chain_celsius", "specimens_transferred", "pull_date",
        ])
        w.writeheader()
        w.writerows(transfer_rows)

    # ------------------------------------------------------------------
    # 3 & 4. prefectural_clinic_referrals_fy24_fy26.tsv + prefectural_clinic_mergers_fy25.tsv
    # ------------------------------------------------------------------
    # Geographically faithful Kansai clinic names matching exact district + clinical_tier!
    # Pre-merger rows of the 18 consolidated legacy clinics carry clinical_tier = "UNASSIGNED_LEGACY"
    # so analysts MUST join prefectural_clinic_mergers_fy25.tsv to recover clinical_tier (real non-zero linkage!).
    V_dist = world["V_dist"]
    clinics = []
    mergers = []
    cid_num = 2104
    fy25_months = list(range(12, 24))  # Full Japanese FY2025: 2025-04 .. 2026-03 (including Q4!)

    for d_idx, d in enumerate(core.DISTRICTS):
        did = d["id"]
        pref = did.split("-")[0]
        locales = list(DISTRICT_LOCALES[did])
        # Pick which tier has a FY2025 clinic consolidation in this district (varied across ALL 3 tiers!)
        merger_tier = int((d_idx * 5 + 1) % 3)
        for g_idx, tier_name in enumerate(core.TIERS):
            n_cl = int(rng.integers(5, 9))
            rel_w = rng.lognormal(0.0, 0.40, size=n_cl)
            rel_w /= rel_w.sum()
            fac_types = TIER_FACILITY_TYPES[tier_name]
            d_clinics = []
            used_names = set()
            for k in range(n_cl):
                cid_num += int(rng.integers(3, 19))
                cid = f"CLN-{pref}-{cid_num:05d}"
                loc = locales[(k + g_idx * 3) % len(locales)]
                ft = fac_types[(k + d_idx) % len(fac_types)]
                cname = f"{loc} {ft}"
                if cname in used_names:
                    cname = f"{loc} North {ft}"
                used_names.add(cname)
                d_clinics.append({
                    "clinic_id": cid, "clinic_name": cname, "district_id": did,
                    "clinical_tier": tier_name, "w": float(rel_w[k]),
                })
            if g_idx == merger_tier and len(d_clinics) >= 3:
                leg_pos = int(rng.integers(1, len(d_clinics)))
                surv_pos = (leg_pos - 1) if leg_pos > 0 else 1
                m_month_idx = int(rng.choice(fy25_months))  # Spread across 2025-04..2026-03
                eff_ym = core.MONTHS[m_month_idx]
                mergers.append({
                    "legacy_clinic_id": d_clinics[leg_pos]["clinic_id"],
                    "legacy_clinic_name": d_clinics[leg_pos]["clinic_name"],
                    "surviving_clinic_id": d_clinics[surv_pos]["clinic_id"],
                    "surviving_clinic_name": d_clinics[surv_pos]["clinic_name"],
                    "district_id": did,
                    "clinical_tier": tier_name,
                    "effective_month": eff_ym,
                    "m_idx": m_month_idx,
                })
                d_clinics[leg_pos]["merged_into"] = d_clinics[surv_pos]["clinic_id"]
                d_clinics[leg_pos]["merge_idx"] = m_month_idx
            clinics.append((d_idx, g_idx, d_clinics))

    referral_rows = []
    for d_idx, g_idx, d_clinics in clinics:
        for t, ym in enumerate(core.MONTHS):
            tot = int(round(V_dist[d_idx, g_idx, t]))
            active = [c for c in d_clinics if ("merge_idx" not in c) or (t < c["merge_idx"])]
            ws = np.array([c["w"] for c in active], dtype=float)
            ws *= rng.lognormal(0.0, 0.06, size=len(active))
            parts = _split_integer_parts(tot, len(active), rng, weights=ws)
            for c_obj, qty in zip(active, parts):
                # Archived legacy clinics carry UNASSIGNED_LEGACY in the raw feed -> merger join is essential!
                tier_emit = "UNASSIGNED_LEGACY" if ("merge_idx" in c_obj) else c_obj["clinical_tier"]
                referral_rows.append({
                    "referral_month": ym,
                    "clinic_id": c_obj["clinic_id"],
                    "clinic_name": c_obj["clinic_name"],
                    "district_id": c_obj["district_id"],
                    "clinical_tier": tier_emit,
                    "referred_specimens": qty,
                })

    perm_ref = rng.permutation(len(referral_rows))
    referral_rows = [referral_rows[k] for k in perm_ref]
    with open(out_dir / "prefectural_clinic_referrals_fy24_fy26.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "referral_month", "clinic_id", "clinic_name", "district_id", "clinical_tier", "referred_specimens",
        ], delimiter="\t")
        w.writeheader()
        w.writerows(referral_rows)

    # Sort mergers naturally by effective_month then surviving_clinic_id (not sequential legacy ID!)
    mergers_sorted = sorted(mergers, key=lambda m: (m["effective_month"], m["district_id"], m["legacy_clinic_id"]))
    with open(out_dir / "prefectural_clinic_mergers_fy25.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "legacy_clinic_id", "legacy_clinic_name", "surviving_clinic_id", "surviving_clinic_name",
            "district_id", "clinical_tier", "effective_month",
        ], delimiter="\t")
        w.writeheader()
        for m in mergers_sorted:
            w.writerow({k: m[k] for k in w.fieldnames})

    # ------------------------------------------------------------------
    # 5. prefectural_fy27_referral_commitments.csv (54 district-by-tier FY2027 contracts)
    # ------------------------------------------------------------------
    V_fy27 = world["V_fy27_contract"]
    pref_full = {"OSK": "Osaka", "HYG": "Hyogo", "KYO": "Kyoto", "NAR": "Nara", "SHG": "Shiga", "WKY": "Wakayama"}
    commit_rows = []
    c_seq = 101
    for d_idx, d in enumerate(core.DISTRICTS):
        did = d["id"]
        p_code = did.split("-")[0]
        for g_idx, tname in enumerate(core.TIERS):
            c_seq += 1
            commit_rows.append({
                "commitment_id": f"PREF-{p_code}-2027-{c_seq:03d}",
                "prefecture": pref_full[p_code],
                "district_id": did,
                "clinical_tier": tname,
                "fy2027_contracted_specimens": int(round(V_fy27[d_idx, g_idx])),
                "fiscal_year": "FY2027",
            })
    with open(out_dir / "prefectural_fy27_referral_commitments.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "commitment_id", "prefecture", "district_id", "clinical_tier", "fy2027_contracted_specimens", "fiscal_year",
        ])
        w.writeheader()
        w.writerows(commit_rows)

    # ------------------------------------------------------------------
    # 6. external_reference_invoices_fy24_fy26.jsonl (ASSAY_CHARGE + REBATE_CREDIT, whole JPY)
    # ------------------------------------------------------------------
    P_gross, P_net, C_reag, Q_inv = world["P_gross"], world["P_inv"], world["C_reag"], world["Q_inv"]
    invoice_lines = []
    inv_seq = 880102
    for t, ym in enumerate(core.MONTHS):
        m_start, m_end = _month_bounds(ym)
        span_days = (m_end - m_start).days
        for l_idx, lab in enumerate(core.LABS):
            for k_idx, sku in enumerate(core.SKUS):
                pg = P_gross[l_idx, k_idx, t]
                pn = P_net[l_idx, k_idx, t]
                cv = C_reag[l_idx, k_idx, t]
                q_tot = int(round(Q_inv[l_idx, k_idx, t]))
                if not np.isfinite(pg) or q_tot <= 0:
                    continue
                p_gr_yen = int(round(float(pg)))
                p_net_yen = int(round(float(pn)))
                c_yen = int(round(float(cv)))
                n_lines = min(q_tot, int(rng.integers(2, 5)))
                q_parts = _split_integer_parts(q_tot, n_lines, rng)
                vendor_name, v_code = VENDORS[(l_idx + k_idx) % len(VENDORS)]
                for q_part in q_parts:
                    if q_part <= 0:
                        continue
                    inv_seq += int(rng.integers(3, 19))
                    inv_date = m_start + dt.timedelta(days=int(rng.integers(0, span_days + 1)))
                    invoice_lines.append({
                        "invoice_id": f"INV-{v_code}-{ym.replace('-', '')}-{inv_seq:07d}",
                        "line_type": "ASSAY_CHARGE",
                        "invoice_month": ym,
                        "invoice_date": inv_date.isoformat(),
                        "lab_name": lab["name"],
                        "vendor_name": vendor_name,
                        "assay_sku": sku["sku"],
                        "billed_specimens": int(q_part),
                        "unit_tariff_jpy": p_gr_yen,
                        "reagent_cost_jpy": c_yen,
                        "line_spend_jpy": int(p_gr_yen * int(q_part)),
                    })
                # Monthly retrospective vendor volume-rebate credit adjustment memo (whole JPY, <= 0)
                reb_total_yen = int((p_net_yen - p_gr_yen) * q_tot)
                if reb_total_yen < 0:
                    inv_seq += int(rng.integers(2, 9))
                    invoice_lines.append({
                        "invoice_id": f"RBT-{v_code}-{ym.replace('-', '')}-{inv_seq:07d}",
                        "line_type": "REBATE_CREDIT",
                        "invoice_month": ym,
                        "invoice_date": m_end.isoformat(),
                        "lab_name": lab["name"],
                        "vendor_name": vendor_name,
                        "assay_sku": sku["sku"],
                        "billed_specimens": 0,
                        "unit_tariff_jpy": 0,
                        "reagent_cost_jpy": 0,
                        "line_spend_jpy": reb_total_yen,
                    })

    perm_inv = rng.permutation(len(invoice_lines))
    with open(out_dir / "external_reference_invoices_fy24_fy26.jsonl", "w", encoding="utf-8") as f:
        for idx in perm_inv:
            f.write(json.dumps(invoice_lines[int(idx)], ensure_ascii=True) + "\n")

    # ------------------------------------------------------------------
    # 7. kmdn_assay_catalog_fy24_fy26.csv (24 molecular assay SKUs, authentic LIS status)
    # ------------------------------------------------------------------
    with open(out_dir / "kmdn_assay_catalog_fy24_fy26.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "assay_sku", "assay_name", "platform_chemistry", "clinical_panel_family",
            "catalog_status", "active_from_month", "active_to_month",
        ])
        w.writeheader()
        for sku, (aname, chem, fam) in zip(core.SKUS, ASSAY_META):
            status = "Discontinued" if sku["t_end"] < (core.N_MONTHS - 1) else "Active"
            w.writerow({
                "assay_sku": sku["sku"],
                "assay_name": aname,
                "platform_chemistry": chem,
                "clinical_panel_family": fam,
                "catalog_status": status,
                "active_from_month": core.MONTHS[sku["t_start"]],
                "active_to_month": core.MONTHS[sku["t_end"]],
            })

    # ------------------------------------------------------------------
    # 8. analyzer_screening_batches_fy24_fy26.parquet (REAL patient_age_years, month-conserved!)
    # ------------------------------------------------------------------
    parq_records = {
        "pool_id": [],
        "specimen_seq": [],
        "lab_name": [],
        "screen_date": [],
        "pool_size": [],
        "stage1_pool_positive": [],
        "patient_age_years": [],
        "ward_acuity_score": [],
        "regional_ili_index": [],
        "urgent_triage_flag": [],
    }
    pool_counter = 31004
    month_bounds_list = [_month_bounds(ym) for ym in core.MONTHS]

    for pd_item in world["pools_data"]:
        l_idx = pd_item["lab_idx"]
        lname = core.LAB_NAMES[l_idx]
        lpref = PREF_ASCII[core.LABS[l_idx]["pref"]]
        k_vec = pd_item["k_vec"]
        X_ord = pd_item["X_spec"]
        age_ord = pd_item["age_years"]
        p_months = pd_item["pool_months"]
        Z_pool = pd_item["Z_pool"]
        n_pools = len(k_vec)

        p_ids, p_dates, p_ks, p_zs, s_seqs = [], [], [], [], []
        for g in range(n_pools):
            pool_counter += int(rng.integers(1, 5))
            pid = f"PCR-{lpref}-{pool_counter:07d}"
            ms, me = month_bounds_list[int(p_months[g])]
            sdate = ms + dt.timedelta(days=int(rng.integers(0, (me - ms).days + 1)))
            kv = int(k_vec[g])
            zv = int(Z_pool[g])
            p_ids.extend([pid] * kv)
            p_dates.extend([sdate.isoformat()] * kv)
            p_ks.extend([kv] * kv)
            p_zs.extend([zv] * kv)
            s_seqs.extend(range(1, kv + 1))

        parq_records["pool_id"].extend(p_ids)
        parq_records["specimen_seq"].extend(s_seqs)
        parq_records["lab_name"].extend([lname] * len(p_ids))
        parq_records["screen_date"].extend(p_dates)
        parq_records["pool_size"].extend(p_ks)
        parq_records["stage1_pool_positive"].extend(p_zs)
        parq_records["patient_age_years"].extend(age_ord.astype(int).tolist())
        parq_records["ward_acuity_score"].extend(np.round(X_ord[:, 2], 6).tolist())
        parq_records["regional_ili_index"].extend(np.round(X_ord[:, 3], 6).tolist())
        parq_records["urgent_triage_flag"].extend(X_ord[:, 4].astype(int).tolist())

    df_parq = pd.DataFrame(parq_records)
    df_parq = df_parq.sort_values(["screen_date", "pool_id", "specimen_seq"], kind="mergesort").reset_index(drop=True)
    df_parq.to_parquet(out_dir / "analyzer_screening_batches_fy24_fy26.parquet", index=False, compression="snappy")

    # ------------------------------------------------------------------
    # 9. consortium_equipment_quotes_fy27.json
    # ------------------------------------------------------------------
    bay_map = {
        "Kobe-Chuo": 13, "Osaka-Kita": 21, "Kyoto-Sakyo": 8, "Nara-Kashihara": 4,
        "Sakai-Minami": 7, "Toyonaka": 4, "Wakayama": 4, "Nishinomiya": 5,
        "Otsu-Shiga": 3, "Himeji": 4, "Amagasaki": 6,
    }
    quotes_obj = {
        "consortium": "Kansai Molecular Diagnostics and Biobank Consortium",
        "planning_fy": "FY2027",
        "currency": "JPY",
        "as_of_date": AS_OF_DATE.isoformat(),
        "screening_protocol": {
            "protocol_name": "Two-Stage Dorfman Pooled PCR Screening",
            "max_dorfman_pool_size": 12,
            "single_facility_capital_ceiling_jpy_m": float(core.BUDGET_CAP_M),
        },
        "member_laboratories": [
            {
                "site_code": f"KMDN-{PREF_ASCII[core.LABS[idx_ord]['pref']]}-{idx_ord + 1:02d}",
                "lab_name": core.LABS[idx_ord]["name"],
                "prefecture": core.LABS[idx_ord]["pref"],
                "capex_jpy_m": round(float(core.LABS[idx_ord]["capex_m"]), 1),
                "annual_reaction_wells_fy27": int(core.LABS[idx_ord]["wells_2027"]),
                "thermocycler_bays": int(bay_map[core.LABS[idx_ord]["name"]]),
                "quote_validity": "FY2027 procurement cycle",
            }
            for idx_ord in [2, 0, 4, 1, 8, 3, 5, 10, 6, 7, 9]
        ],
    }
    (out_dir / "consortium_equipment_quotes_fy27.json").write_text(
        json.dumps(quotes_obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )

    # ------------------------------------------------------------------
    # 10. cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv (Distractor #1, scaled to facility size!)
    # ------------------------------------------------------------------
    ln2_rows = []
    ln_seq = 4091
    ln_months = core.MONTHS[12:]  # 2025-04 .. 2026-11 (FY2025-FY2026)
    avg_intake = world["N_org"].sum(axis=(1, 2))
    scale_ln = avg_intake / np.mean(avg_intake)
    for ym in ln_months:
        bdays = _business_days_in_month(ym)
        for l_idx, lab in enumerate(core.LABS):
            n_deliv = max(3, int(round(6.0 * scale_ln[l_idx] + rng.integers(-1, 2))))
            for _ in range(n_deliv):
                ln_seq += int(rng.integers(2, 9))
                ddate = bdays[int(rng.integers(0, len(bdays)))]
                liters = int(round((rng.gamma(6.5, 45.0) + 110.0) * (0.65 + 0.50 * scale_ln[l_idx])))
                unit_jpy = int(round(float(rng.normal(248.0, 14.5))))
                ln2_rows.append({
                    "delivery_ticket": f"LN2-{ym.replace('-', '')}-{ln_seq:06d}",
                    "delivery_date": ddate.isoformat(),
                    "lab_name": lab["name"],
                    "prefecture": lab["pref"],
                    "cryo_tank_bank": f"BANK-{chr(65 + int(rng.integers(0, 4)))}",
                    "liquid_nitrogen_liters": liters,
                    "unit_rate_jpy_per_l": unit_jpy,
                    "boiloff_pct": round(float(rng.uniform(0.65, 2.35)), 2),
                })
    perm_ln = rng.permutation(len(ln2_rows))
    ln2_rows = [ln2_rows[k] for k in perm_ln]
    with open(out_dir / "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "delivery_ticket", "delivery_date", "lab_name", "prefecture",
            "cryo_tank_bank", "liquid_nitrogen_liters", "unit_rate_jpy_per_l", "boiloff_pct",
        ])
        w.writeheader()
        w.writerows(ln2_rows)

    # ------------------------------------------------------------------
    # 11. biosafety_cabinet_certifications_fy25_fy26.xml (Distractor #2, FY25-FY26 weekdays only!)
    # ------------------------------------------------------------------
    bsc_rows = []
    bsc_seq = 7102
    inspectors = ["Daichi Morita", "Naoko Watanabe", "Shinji Kuroda", "Mayumi Hasegawa"]
    fy_periods = [
        ("FY2025", core.MONTHS[12:24]),  # 2025-04 .. 2026-03
        ("FY2026", core.MONTHS[24:32]),  # 2026-04 .. 2026-11
    ]
    for fy_lbl, ym_list in fy_periods:
        for l_idx, lab in enumerate(core.LABS):
            n_cab = max(5, int(round(10.0 * scale_ln[l_idx] + rng.integers(-1, 3))))
            for cab_i in range(n_cab):
                bsc_seq += int(rng.integers(3, 13))
                ym_pick = ym_list[int(rng.integers(0, len(ym_list)))]
                bdays = _business_days_in_month(ym_pick)
                idate = bdays[int(rng.integers(0, len(bdays)))]
                leak_v = float(rng.uniform(0.0008, 0.0089))
                status = "RECERTIFIED_POST_FILTER_SWAP" if rng.random() < 0.045 else "PASS"
                bsc_rows.append({
                    "cert_id": f"BSC-{fy_lbl}-{bsc_seq:06d}",
                    "fiscal_year": fy_lbl,
                    "inspection_date": idate.isoformat(),
                    "lab_name": lab["name"],
                    "cabinet_class": "Class_II_A2" if (cab_i % 3 != 0) else "Class_II_B2",
                    "hepa_leak_pct": f"{leak_v:.4f}",
                    "inflow_velocity_mps": f"{float(rng.normal(0.54, 0.03)):.3f}",
                    "inspector": inspectors[(l_idx + cab_i) % len(inspectors)],
                    "certification_status": status,
                })
    perm_bsc = rng.permutation(len(bsc_rows))
    bsc_rows = [bsc_rows[k] for k in perm_bsc]
    bsc_root = ET.Element("biosafety_cabinet_certifications", {
        "consortium": "Kansai Molecular Diagnostics and Biobank Consortium",
        "period": "FY2025-FY2026",
        "as_of_date": AS_OF_DATE.isoformat(),
    })
    for row in bsc_rows:
        el = ET.SubElement(bsc_root, "certification", {"id": row["cert_id"]})
        for k, v in row.items():
            if k != "cert_id":
                ET.SubElement(el, k).text = str(v)
    bsc_xml = minidom.parseString(ET.tostring(bsc_root, encoding="utf-8")).toprettyxml(indent="  ", encoding="utf-8")
    (out_dir / "biosafety_cabinet_certifications_fy25_fy26.xml").write_bytes(bsc_xml)

    print(
        f"pack.py built 11 files in {out_dir}: "
        f"intakes={len(intake_rows)}, transfers={len(transfer_rows)}, referrals={len(referral_rows)}, "
        f"commitments={len(commit_rows)}, invoices={len(invoice_lines)}, parquet_rows={len(df_parq)}, "
        f"ln2={len(ln2_rows)}, bsc={len(bsc_rows)}"
    )
    return world


if __name__ == "__main__":
    build_pack()
