"""Generate all CSV and XLSX input files for ag_task3/target/ strictly from core.simulate_world(SEED).

10 active CSV/XLSX/PDF files + 3 unlabelled distractors = 13 files across 3 formats (CSV, XLSX, PDF):
  Active CSVs (7):
    1. clinical_swab_register_2026.csv        (~30,750 rows: 29,400 FINAL + ~1,350 INTERIM, >20k CSV #1)
    2. serology_dbs_survey_2026.csv           (~13,220 rows: 12,600 FINAL + ~620 INTERIM, >200pp CSV #2)
    3. tripartite_paired_swabs_2026.csv       (4,500 paired tripartite diagnostic specimens)
    4. wastewater_daily_surveillance_2026.csv (1,260 catchment-days with copies/mL vs copies/L plant unit drift)
    5. interlab_transfer_aliquots_2026.csv    (108 blinded transfer-aliquot readings: 36 aliquots x 3 regional labs)
    6. catchment_code_crosswalk.csv           (7 active + 2 retired historical DHB codes)
    7. clinic_testing_summary_2026.csv        (monthly reconciled FINAL clinical swab control counts)
  Active XLSX (1):
    8. winter_surveillance_outlook_2027.xlsx  (Catchment_Outlook_2027 + Surveillance_Thresholds_2027)
  Active PDFs (2, written by docs.py):
    9. osph_surveillance_standard_2027.pdf    (Standard OSPH-SURV-2027, clean 1-page typography)
   10. osph_winter_preparedness_brief_2027.pdf
  Unlabelled Distractors (3):
   11. hospital_bed_occupancy_2026.xlsx
   12. ambulance_response_times_2026.csv
   13. immunization_clinic_schedule_2026.pdf  (written by docs.py, distinct author Maddison Russell)
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, HERE)
sys.path.insert(0, WRITERS)
import core as C  # noqa: E402
import postprocess  # noqa: E402

ORG = "Otago & Southland Public Health Directorate"
AS_OF = "2027-02-01"
NZDT = dt.timezone(dt.timedelta(hours=13))

PEOPLE = {
    "director": "Andrew Enright",
    "biostat": "Hamish Godfrey",
    "epi": "Tessa Carter",
    "ww": "Steven Kennedy",
    "virology": "Paul Doyle",
    "immun": "Maddison Russell",
}

CATCH_META = {
    "DUNE-01": ("OT-01", "Dunedin Metropolitan & Peninsula", "WWTP-TAHUNA", "LAB_NORTH"),
    "INVE-02": ("SL-02", "Invercargill & Bluff Basin", "WWTP-CLIFTON", "LAB_SOUTH"),
    "QUEE-03": ("OT-03", "Queenstown-Lakes & Wakatipu", "WWTP-SHOTOVER", "LAB_NORTH"),
    "OAMA-04": ("OT-04", "Waitaki & Oamaru Coastal", "WWTP-OAMARU", "LAB_ALPINE"),
    "CLUT-05": ("OT-05", "Clutha & Balclutha Valley", "WWTP-BALCLUTHA", "LAB_ALPINE"),
    "GORE-06": ("SL-06", "Gore & Eastern Southland", "WWTP-MATAURA", "LAB_ALPINE"),
    "FIOR-07": ("SL-07", "Fiordland & Western Southland", "WWTP-TEANAU", "LAB_SOUTH"),
}

# Two smaller regional wastewater laboratories export RNA concentrations in copies/L (1,000 x copies/mL)
COPIES_PER_L_CATCHMENTS = {"OAMA-04", "GORE-06"}

FILES = {
    "swabs": "clinical_swab_register_2026.csv",
    "serology": "serology_dbs_survey_2026.csv",
    "tripartite": "tripartite_paired_swabs_2026.csv",
    "wastewater": "wastewater_daily_surveillance_2026.csv",
    "aliquots": "interlab_transfer_aliquots_2026.csv",
    "xwalk": "catchment_code_crosswalk.csv",
    "clinic_sum": "clinic_testing_summary_2026.csv",
    "outlook_xlsx": "winter_surveillance_outlook_2027.xlsx",
    "bed_xlsx": "hospital_bed_occupancy_2026.xlsx",
    "ambulance_csv": "ambulance_response_times_2026.csv",
}

AGE_BANDS = ["0-14", "15-29", "30-49", "50-64", "65+"]
NZ_HOLIDAYS_2026 = {
    dt.date(2026, 4, 3), dt.date(2026, 4, 6), dt.date(2026, 4, 27),
    dt.date(2026, 6, 1), dt.date(2026, 7, 10),
}


def _winter_dates_2026():
    """180 consecutive southern-hemisphere respiratory surveillance days starting 2026-04-01."""
    start = dt.date(2026, 4, 1)
    return [start + dt.timedelta(days=i) for i in range(C.N_DAYS)]


def _nz_business_dates(d_start, d_end):
    out = []
    cur = d_start
    while cur <= d_end:
        if cur.weekday() < 5 and cur not in NZ_HOLIDAYS_2026:
            out.append(cur)
        cur += dt.timedelta(days=1)
    return out


def _fmt_date(d, legacy_nz=False):
    return d.strftime("%d/%m/%Y") if legacy_nz else d.isoformat()


def _write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _style_sheet(ws, widths):
    hdr_fill = PatternFill("solid", fgColor="1B4332")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for idx, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = w
    ws.freeze_panes = "A2"


def write_all(out_dir, data):
    rng = np.random.default_rng(C.SEED + 501)
    season_dates = _winter_dates_2026()
    biz_dates = _nz_business_dates(dt.date(2026, 4, 1), dt.date(2026, 9, 27))

    # 1. catchment_code_crosswalk.csv
    xrows = []
    for c in C.CATCHMENTS:
        leg, name, wwtp, lab = CATCH_META[c]
        xrows.append([c, leg, name, lab, wwtp, f"{C.POP_K[c]:.1f}", "ACTIVE"])
    xrows.append(["OTAG-98", "OT-98", "Central Otago Legacy Board (Merged 2023)", "LAB_NORTH", "WWTP-LEGACY1", "0.0", "RETIRED"])
    xrows.append(["SOUT-99", "SL-99", "Southland Rural Legacy Board (Merged 2023)", "LAB_SOUTH", "WWTP-LEGACY2", "0.0", "RETIRED"])
    _write_csv(
        os.path.join(out_dir, FILES["xwalk"]),
        ["catchment_id", "legacy_dhb_code", "catchment_name", "regional_serology_lab",
         "wastewater_plant_id", "resident_population_k", "status"],
        xrows,
    )

    # 2. clinical_swab_register_2026.csv (29,400 FINAL rows + ~1,350 INTERIM amendments)
    swab_rows = []
    clinic_counts = {}
    spec_seq = 100001
    for c in C.CATCHMENTS:
        sc = data["s1"][c]
        leg = CATCH_META[c][0]
        n_plat = sc["n_plat"]
        k_pos = sc["k_pos"]
        for p_idx, pname in enumerate(C.PLATFORMS):
            n_p = int(n_plat[p_idx])
            k_p = int(k_pos[p_idx])
            outcomes = np.zeros(n_p, dtype=int)
            outcomes[:k_p] = 1
            rng.shuffle(outcomes)
            d_idxs = rng.integers(0, len(season_dates), size=n_p)
            for i in range(n_p):
                d = season_dates[int(d_idxs[i])]
                use_leg = d < dt.date(2026, 6, 1)
                ccode = leg if use_leg else c
                dstr = _fmt_date(d, legacy_nz=use_leg)
                cid = f"CLN-{c[:4]}-{int(rng.integers(1, 7)):02d}"
                age_b = AGE_BANDS[int(rng.integers(0, len(AGE_BANDS)))]
                pos_flag = "Y" if outcomes[i] == 1 else "N"
                sid = f"SWB-2026-{spec_seq:06d}"
                spec_seq += 1
                swab_rows.append([sid, dstr, ccode, cid, pname, pos_flag, age_b, "FINAL"])
                ym = d.strftime("%Y-%m")
                key = (ym, c, pname)
                if key not in clinic_counts:
                    clinic_counts[key] = [0, 0]
                clinic_counts[key][0] += 1
                clinic_counts[key][1] += int(outcomes[i])

                # ~4.6% superseded INTERIM preliminary assay rows (different preliminary result/timestamp)
                if rng.random() < 0.046:
                    alt_flag = "N" if pos_flag == "Y" else "Y"
                    swab_rows.append([f"{sid}-INT", dstr, ccode, cid, pname, alt_flag, age_b, "INTERIM"])

    rng.shuffle(swab_rows)
    _write_csv(
        os.path.join(out_dir, FILES["swabs"]),
        ["specimen_id", "collection_date", "catchment_code", "clinic_id",
         "diagnostic_platform", "swab_result_positive", "patient_age_band", "record_status"],
        swab_rows,
    )

    # 3. clinic_testing_summary_2026.csv (monthly FINAL control totals)
    sum_rows = []
    for (ym, c, pname) in sorted(clinic_counts.keys()):
        nt, kp = clinic_counts[(ym, c, pname)]
        sum_rows.append([ym, c, pname, nt, kp, f"{kp / max(1, nt):.4f}"])
    _write_csv(
        os.path.join(out_dir, FILES["clinic_sum"]),
        ["collection_month", "catchment_id", "diagnostic_platform", "final_swabs_tested",
         "final_positive_swabs", "observed_positivity_rate"],
        sum_rows,
    )

    # 4. tripartite_paired_swabs_2026.csv (exact 4,500 rows matching data["tri_counts"])
    strata_names = ["STRATUM_LOW", "STRATUM_MID", "STRATUM_HIGH"]
    tri_rows = []
    tseq = 50001
    for s_i, sname in enumerate(strata_names):
        counts_8 = data["tri_counts"][s_i].astype(int)
        for cell_idx in range(8):
            y0 = "Y" if ((cell_idx >> 2) & 1) else "N"
            y1 = "Y" if ((cell_idx >> 1) & 1) else "N"
            y2 = "Y" if (cell_idx & 1) else "N"
            for _ in range(int(counts_8[cell_idx])):
                d = biz_dates[int(rng.integers(0, len(biz_dates)))]
                site = f"SENT-{s_i + 1:02d}-{int(rng.integers(1, 5)):02d}"
                tri_rows.append([
                    f"TRI-2026-{tseq:05d}", d.isoformat(), sname, site, y0, y1, y2,
                ])
                tseq += 1
    rng.shuffle(tri_rows)
    _write_csv(
        os.path.join(out_dir, FILES["tripartite"]),
        ["paired_sample_id", "collection_date", "prevalence_stratum", "sentinel_site_id",
         "fast_ag_positive", "multiplex_positive", "sentinel_pcr_positive"],
        tri_rows,
    )

    # 5. wastewater_daily_surveillance_2026.csv (1,260 rows: 7 catchments x 180 days)
    ww_rows = []
    wseq = 20001
    for c in C.CATCHMENTS:
        sc = data["s2"][c]
        leg, _, wwtp, _ = CATCH_META[c]
        in_liters = c in COPIES_PER_L_CATCHMENTS
        for t_i, d in enumerate(season_dates):
            use_leg = d < dt.date(2026, 6, 1)
            ccode = leg if use_leg else c
            dstr = _fmt_date(d, legacy_nz=use_leg)
            c_ml = float(sc["c_obs"][t_i])
            conc = c_ml * 1000.0 if in_liters else c_ml
            unit = "copies/L" if in_liters else "copies/mL"
            q_dry = float(sc["q_dry"])
            q_obs = float(sc["q_obs"][t_i])
            rain_mm = max(0.0, (q_obs / q_dry - 1.0) * 18.5 + float(rng.normal(0.0, 1.4)))
            ww_rows.append([
                f"WW-2026-{wseq:05d}", dstr, ccode, wwtp,
                f"{conc:.4f}", unit, f"{q_obs:.4f}", f"{q_dry:.4f}", f"{rain_mm:.1f}",
            ])
            wseq += 1
    rng.shuffle(ww_rows)
    _write_csv(
        os.path.join(out_dir, FILES["wastewater"]),
        ["sample_id", "sample_date", "catchment_code", "plant_id",
         "rna_concentration", "rna_unit", "inflow_mld", "dry_weather_flow_mld", "rainfall_mm"],
        ww_rows,
    )

    # 6. serology_dbs_survey_2026.csv (12,600 FINAL rows + ~620 INTERIM rows)
    sero_rows = []
    sseq = 300001
    for c in C.CATCHMENTS:
        sc = data["s3"][c]
        leg, _, _, lab = CATCH_META[c]
        y_vals = sc["y_lab"]
        for i, yv in enumerate(y_vals):
            d = biz_dates[int(rng.integers(0, len(biz_dates)))]
            use_leg = d < dt.date(2026, 6, 1)
            ccode = leg if use_leg else c
            dstr = _fmt_date(d, legacy_nz=use_leg)
            age_b = AGE_BANDS[int(rng.integers(0, len(AGE_BANDS)))]
            cid = f"DBS-2026-{sseq:06d}"
            sseq += 1
            sero_rows.append([cid, dstr, ccode, lab, f"{float(yv):.5f}", age_b, "FINAL"])
            if rng.random() < 0.049:
                sero_rows.append([f"{cid}-INT", dstr, ccode, lab,
                                  f"{float(yv) + float(rng.normal(0.0, 0.12)):.5f}", age_b, "INTERIM"])
    rng.shuffle(sero_rows)
    _write_csv(
        os.path.join(out_dir, FILES["serology"]),
        ["dbs_card_id", "collection_date", "catchment_code", "processing_lab_id",
         "igg_raw_od_iu_ml", "participant_age_band", "record_status"],
        sero_rows,
    )

    # 7. interlab_transfer_aliquots_2026.csv (108 rows: 36 aliquots x 3 regional labs)
    aliq_rows = []
    x_ref = data["aliq_ref"]
    y_obs = data["aliq_obs"]
    panel_dates = [dt.date(2026, 5, 14), dt.date(2026, 7, 16), dt.date(2026, 9, 10)]
    for a_i in range(len(x_ref)):
        batch_id = f"EQA-2026-B{(a_i // 12) + 1:02d}"
        pdate = panel_dates[a_i // 12].isoformat()
        aid = f"ALQ-{a_i + 1:03d}"
        for l_i, lname in enumerate(C.LABS):
            aliq_rows.append([
                batch_id, aid, pdate, f"{float(x_ref[a_i]):.5f}", lname, f"{float(y_obs[l_i, a_i]):.5f}",
            ])
    rng.shuffle(aliq_rows)
    _write_csv(
        os.path.join(out_dir, FILES["aliquots"]),
        ["aliquot_batch_id", "aliquot_id", "panel_date", "national_ref_iu_ml",
         "regional_lab_id", "lab_measured_iu_ml"],
        aliq_rows,
    )

    # 8. winter_surveillance_outlook_2027.xlsx (Active outlook + policy thresholds)
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Catchment_Outlook_2027"
    ws1.append([
        "catchment_id", "catchment_name", "resident_population_k",
        "projected_swab_rate_2027", "ww_winter_mult_2027", "sero_scale_2027", "regional_serology_lab",
    ])
    for c in C.CATCHMENTS:
        cp = C.CATCH_PARAMS[c]
        _, cname, _, lab = CATCH_META[c]
        ws1.append([
            c, cname, float(C.POP_K[c]), float(cp["swab_rate_2027"]),
            float(cp["ww_mult_2027"]), float(cp["sero_scale_2027"]), lab,
        ])
    _style_sheet(ws1, [14, 34, 22, 24, 20, 18, 22])

    ws2 = wb.create_sheet("Surveillance_Thresholds_2027")
    ws2.append(["parameter_code", "description", "value", "unit"])
    ws2.append(["TIER_ALERT_MIN", "Outbreak Alert intervention tier lower bound (inclusive)", 95.0, "cases_per_100k"])
    ws2.append(["TIER_WATCH_MIN", "Elevated Watch intervention tier lower bound (inclusive)", 60.0, "cases_per_100k"])
    ws2.append(["SERO_REF_CUTOFF_IU_ML", "National Reference IgG seropositivity threshold", 1.65, "IU_per_mL"])
    ws2.append(["PEAK_WW_TOP_DAYS", "Peak winter subclinical wastewater averaging window", 14, "top_days"])
    _style_sheet(ws2, [24, 54, 14, 18])

    out_xlsx = os.path.join(out_dir, FILES["outlook_xlsx"])
    wb.save(out_xlsx)
    postprocess.normalize_ooxml(
        out_xlsx, PEOPLE["epi"], PEOPLE["director"],
        "2027-01-12T08:15:00Z", "2027-01-24T04:41:12Z",
        excel=True, company=ORG,
    )

    # 9. Distractor XLSX: hospital_bed_occupancy_2026.xlsx (unlabelled regional acute bed stats)
    wb_d = openpyxl.Workbook()
    wsd = wb_d.active
    wsd.title = "Acute_Bed_Occupancy_2026"
    wsd.append(["facility_code", "hospital_name", "catchment_id", "staffed_acute_beds",
                "winter_mean_occupancy_pct", "icu_beds", "elective_deferrals_2026"])
    hosp_rows = [
        ("HOSP-DUN", "Dunedin Public Hospital", "DUNE-01", 388, 86.4, 22, 142),
        ("HOSP-INV", "Southland Hospital Kew", "INVE-02", 174, 82.9, 10, 68),
        ("HOSP-QST", "Lakes District Hospital", "QUEE-03", 42, 79.1, 4, 19),
        ("HOSP-OAM", "Oamaru Community Hospital", "OAMA-04", 36, 77.5, 2, 14),
        ("HOSP-BAL", "Clutha Health First", "CLUT-05", 24, 74.2, 2, 11),
        ("HOSP-GOR", "Gore Health Hospital", "GORE-06", 20, 71.8, 2, 9),
        ("HOSP-TEA", "Fiordland Medical Centre", "FIOR-07", 14, 68.5, 1, 6),
    ]
    for hr in hosp_rows:
        wsd.append(list(hr))
    _style_sheet(wsd, [14, 28, 14, 20, 24, 12, 22])
    bed_xlsx = os.path.join(out_dir, FILES["bed_xlsx"])
    wb_d.save(bed_xlsx)
    postprocess.normalize_ooxml(
        bed_xlsx, PEOPLE["virology"], PEOPLE["director"],
        "2027-01-08T03:10:00Z", "2027-01-19T02:22:05Z",
        excel=True, company=ORG,
    )

    # 10. Distractor CSV: ambulance_response_times_2026.csv (2,500 independent dispatch logs)
    amb_rows = []
    priorities = ["PURPLE", "RED", "ORANGE", "GREEN"]
    for i in range(2500):
        d = season_dates[int(rng.integers(0, len(season_dates)))]
        c = C.CATCHMENTS[int(rng.integers(0, len(C.CATCHMENTS)))]
        pr = priorities[int(rng.choice([0, 1, 2, 3], p=[0.04, 0.24, 0.44, 0.28]))]
        resp_min = round(float(rng.gamma(4.2, 2.8) + (4.5 if c in ("FIOR-07", "CLUT-05") else 0.0)), 1)
        amb_rows.append([f"AMB-2026-{i + 1:05d}", d.isoformat(), c, pr, f"{resp_min:.1f}",
                         "Y" if resp_min <= 15.0 else "N"])
    _write_csv(
        os.path.join(out_dir, FILES["ambulance_csv"]),
        ["dispatch_id", "dispatch_date", "catchment_id", "triage_priority",
         "response_minutes", "sla_met"],
        amb_rows,
    )
