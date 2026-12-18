#!/usr/bin/env python3
"""template_check.py -- Mandatory post-architect planted-model-race, structural clone & anti-template gate (2026-12-13 / 2026-12-17).

    python3 .claude/skills/fingerprint/template_check.py taskNN [--enforce]
    python3 .claude/skills/fingerprint/template_check.py --all
    python3 .claude/skills/fingerprint/template_check.py --selftest

Run immediately after stump-architect finishes Stages 0-2 (before Stage 3 pack generation) and again
inside precut.py and gates.py. Refuses any draw that:
  - violates the 2026-12-17 Planted Model Races policy (guidelines/client/planted-model-races-2026-12-17.md),
  - reuses the client-banned 2026-12-13 Gen-1 additive house skeleton (anti-templating-audit-2026-12-13.md),
  - reuses the client-banned 2026-12-17 Gen-2 synthetic 3-stream estimator-trick recipe
    (anti-templating-audit-2026-12-17.md: policy PDF with required forecasts + 3 disjoint simulated streams
    each hiding 1 math trick + unit-cutover/SQLite/Provisional-vs-Ratified wrapper + ratified tier table),
  - uses 100% or partial synthetic/generated deciding data on draws >= 2026-12-17 (past approved builds stay grandfathered),
  - games skeleton.combination_structure labels against the actual combine equation, or
  - clones the structural shape of an existing live, submitted, or approved build.

Twelve structural and provenance checks:
  1. template.parallel_channels             BLOCK  per-unit sum of 3-4 parallel additive channels (Gen-1 retired)
  2. template.cleaning_boilerplate          BLOCK  >=3/4 Gen-1 boilerplate opening tells
  3. template.closeout_scaffold             BLOCK  F1/F2/F3 closed-archive scaffold, drop-one lattice, or method grid
  4. template.gen2_three_stream_recipe      BLOCK  >=3/6 tells of the retired 2026-12-17 Gen-2 factory recipe
  5. template.synthetic_pack_retired        BLOCK  pure synthetic/simulated pack on draws >= 2026-12-17
  6. template.combo_honesty                 BLOCK  declared combination_structure contradicts actual combine math
  7. template.structural_clone              BLOCK  7-axis vector (combination_structure, decision_form, unit_grain,
                                                   input_format_mix via Jaccard >= 0.70, deliverable_set,
                                                   cleaning_archetype, recipe_family) repeats recent/committed pair
                                                   or matches >=4/7 axes of any live/approved build
  8. template.skeleton_guard                BLOCK  any hard BLOCK from skeleton.py (closed strategies, Fellow-ID
                                                   banned/approved lessons & concept aliases, step_kinds diversity
                                                   & max-1 model-choice, RUNS collision, house shell)
  9. template.rubric_balance                WARN/  step shares + REC (15) + IF (10) mismatch or <2 hard steps
                                            BLOCK  unable to hold a 2-hard-step miss <= 45/100
 10. template.format_monoculture            WARN   pack relies solely on flat CSVs + 1 PDF without format diversity
 11a. template.planted_model_race_generated BLOCK  deciding outcome columns come from author-generated/simulated data
                                                   or RNG formulas instead of verified real public data (2026-12-17 ban;
                                                   WARN on pre-2026-12-17 live builds)
 11b. template.planted_model_race_contest   BLOCK  shipped governing document or design note sets up a model-selection
                                                   contest (lowest holdout RMSE/MAPE/Brier, BIC, CV, or diagnostic-test
                                                   winner; 2026-12-17 ban; WARN on pre-2026-12-17 live builds)

Zero token cost; spawns no agent; exit 0 on PASS/WARN, exit 1 on any BLOCK.
"""
import json
import os
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
CARDS_DIR = HERE / "cards"
ENFORCE_FROM = "2026-12-13"
ENFORCE_GEN2_FROM = "2026-12-17"
PLANTED_RACE_FROM = "2026-12-17"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import skeleton  # noqa: E402


def _task_dir(arg):
    p = Path(arg)
    if p.is_dir():
        return p.resolve()
    m = re.fullmatch(r"((?:[a-z]+_)?task\d+)", arg.strip())
    if m:
        return (REPO / m.group(1)).resolve()
    m = re.fullmatch(r"(\d+)", arg.strip())
    if m:
        return (REPO / ("task" + m.group(1))).resolve()
    return p.resolve()


def _read_text(path, limit=None):
    try:
        txt = Path(path).read_text(encoding="utf-8", errors="ignore")
        return txt[:limit] if limit else txt
    except Exception:
        return ""


def _read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return {}


def _section(note_text, heading):
    m = re.search(r"^##\s+" + re.escape(heading) + r"\s*$(.*?)(?=^##\s+|\Z)", note_text, re.M | re.S)
    return m.group(1).strip() if m else ""


def _xlsx_sheets(path):
    try:
        with zipfile.ZipFile(path) as zf:
            wb = zf.read("xl/workbook.xml").decode("utf-8", "ignore")
            return re.findall(r'name="([^"]+)"', wb)
    except Exception:
        return []


def _target_files_of(tdir):
    t_sub = tdir / "target"
    if t_sub.is_dir():
        return sorted(f.name for f in t_sub.rglob("*") if f.is_file())
    t_zip = tdir / "target.zip"
    if t_zip.is_file():
        try:
            with zipfile.ZipFile(t_zip) as zf:
                return sorted(Path(n).name for n in zf.namelist() if not n.endswith("/") and not n.startswith("__MACOSX"))
        except Exception:
            pass
    return []


def _extract_cleaning_tells(card, note_text, target_files):
    """Detect Michael's 4-piece Gen-1 boilerplate Layer-1 cleaning opening."""
    layer1_str = " ".join(card.get("layer1") or []) if isinstance(card, dict) else ""
    brief = _section(note_text, "Build brief")
    deep = _section(note_text, "Deep reasoning")
    blob = (layer1_str + "\n" + brief + "\n" + deep).lower()

    tells = []
    has_iso_dmy = bool(re.search(
        r"(?:mixed|both|dual).{0,60}(?:iso|yyyy-mm-dd).{0,60}(?:dd/mm/yyyy|day-first|european|portuguese|french|italian|british|german)"
        r"|(?:dd/mm/yyyy|day-first).{0,60}(?:iso|yyyy-mm-dd)",
        blob, re.S,
    ))
    if has_iso_dmy:
        tells.append("mixed_iso_dmy_dates")

    has_retries = bool(re.search(
        r"\b(?:batch\s+retr|retransmission\s+dup|exact\s+(?:batch\s+)?dup|duplicate\s+(?:nightly|batch|scada|extract|upload|feed|sync|retry)|"
        r"retried\s+(?:batch|extract|rows|exports)|repeated\s+batch)",
        blob,
    ))
    if has_retries:
        tells.append("batch_retry_duplicates")

    has_status_junk = bool(re.search(
        r"\b(?:test\s*/\s*cancelled|cancelled\s*/\s*test|test,\s*cancelled|sandbox\s+(?:rows|entries|records)|"
        r"cancelled\s+test|test\s+and\s+cancelled|diagnostic\s*/\s*test|non-active\s+test)\b",
        blob,
    ))
    if has_status_junk:
        tells.append("test_cancelled_sandbox_rows")

    fn_blob = " ".join(target_files).lower() + "\n" + brief.lower() + "\n" + layer1_str.lower()
    admin_dist_hits = re.findall(
        r"\b(?:fleet|fuel|diesel|vehicle|vegetation|trimming|facilities|office_lease|headquarters|parking|canteen|"
        r"lighting|pallet|commuting|uniform|cleaning_contract|landscaping|datacentre_lease|bucket_inspection|sf6_gas)\b",
        fn_blob,
    )
    has_csv_distractor_pair = (len(set(admin_dist_hits)) >= 2) or bool(re.search(
        r"(?:two|2)\s+unlabelled\s+(?:operational\s+|administrative\s+)?distractors?.{0,140}\.csv",
        blob, re.S,
    ))
    if has_csv_distractor_pair:
        tells.append("generic_admin_csv_distractor_pair")

    return tells


def _extract_input_formats(note_text, target_files):
    """Classify the pack's file format mix from target/ or Design Note Build brief."""
    exts = set()
    for fn in target_files:
        ext = Path(fn).suffix.lower().lstrip(".")
        if ext:
            exts.add(ext)
    if not exts and note_text:
        brief = _section(note_text, "Build brief")
        for ext in re.findall(r"\b[\w\-]+\.(csv|tsv|xlsx|xls|pdf|json|jsonl|ndjson|sqlite|db|sqlite3|xml|html|txt|log|parquet|md|yaml|ini|conf)\b", brief, re.I):
            exts.add(ext.lower())
    if not exts:
        return "unknown"
    rich = exts - {"csv", "pdf"}
    if not rich:
        return "csv_plus_pdf_only"
    return "+".join(sorted(exts))


def _format_set(fmt_str):
    if not fmt_str or fmt_str in ("unknown", "csv_plus_pdf_only"):
        return set()
    return {x for x in fmt_str.split("+") if x}


def _formats_match(fmt_a, fmt_b):
    """Jaccard >= 0.70 on extension sets (fixes blind spot where 6/7 identical extensions counted as 0 match)."""
    if fmt_a == fmt_b and fmt_a not in ("unknown", ""):
        return True
    sa, sb = _format_set(fmt_a), _format_set(fmt_b)
    if len(sa) >= 3 and len(sb) >= 3:
        inter = len(sa & sb)
        union = len(sa | sb)
        return union > 0 and (inter / float(union)) >= 0.70
    return False


def _is_pure_synthetic(card, note_text, meta):
    """Detect whether the build relies purely on synthetic/simulated data with no real public/empirical dataset."""
    spine_src = str(((card or {}).get("spine") or {}).get("source") or "").strip().lower()
    prov_sec = _section(note_text, "Data provenance").lower()
    meta_files = meta.get("files") if isinstance(meta, dict) else None
    file_srcs = " ".join(str(f.get("source") or "") for f in (meta_files or []) if isinstance(f, dict)).lower()
    meta_lic = str((meta or {}).get("license") or "").lower()
    combined = " | ".join([spine_src, prov_sec, file_srcs, meta_lic])

    real_markers = bool(re.search(
        r"\b(?:public\s+dataset|real\s+(?:public|empirical|government|regulatory|agency|historical|clinical|census|registry|administrative)|"
        r"https?://|doi:|kaggle|zenodo|data\.gov|eurostat|fred\b|sec\s+edgar|cms\s+open|noaa|usgs|epa\s+|cdc\s+|"
        r"bureau\s+of\s+labor|census\s+bureau|world\s+bank|oecd|imf|ons\.gov|abs\.gov|statcan|eia\.gov|ferc|"
        r"huggingface|uci\s+ml|github\.com/|zenodo\.org|figshare|dataverse|nhanes|mimic|faers|hmrc|fda|bts\.gov|faa|"
        r"real_public:|real_empirical:)\b",
        combined, re.I,
    ))
    synth_markers = bool(re.search(
        r"\b(?:synthetic|simulated|generated\s+by|pack\.py|core\.py|no\s+public\s+data|authored\s+under)\b",
        combined, re.I,
    ))
    if real_markers:
        return False, "real/public empirical provenance found"
    if synth_markers or spine_src in ("synthetic", "simulated", "generated"):
        return True, "spine/metadata/provenance declares purely synthetic or simulated data with no real empirical source"
    return False, "provenance not explicitly synthetic"


def _classify_cleaning_archetype(card, note_text, target_files, tells, is_synth):
    """Classify Layer-1 hygiene into meaningful archetypes so Gen-2 wrappers match each other instead of hiding behind 'custom_domain_hygiene'."""
    if len(tells) >= 3:
        return "boilerplate_quartet"
    l1_blob = (
        " ".join(card.get("layer1") or []) + "\n"
        + _section(note_text, "Build brief") + "\n"
        + " ".join(target_files)
    ).lower()
    has_cutover = bool(re.search(r"\b(?:cutover|unit\s+transition|basis\s+cutover|deci-|scale\s+cutover|firmware\s+v1|reporting[- ]basis)\b", l1_blob))
    has_sqlite = bool(re.search(r"\b(?:sqlite|\.sqlite|\.db)\b", l1_blob))
    has_prov_rat = bool(re.search(r"\b(?:provisional|ratified|superseded_prelim|finalized\s+audit_version)\b", l1_blob))
    if has_cutover and has_sqlite and has_prov_rat:
        return "gen2_cutover_sqlite_provisional"
    if has_cutover and has_sqlite:
        return "unit_cutover_plus_sqlite"
    if tells:
        return "mixed:" + ",".join(sorted(tells))
    return "real_data_empirical_mess" if not is_synth else "synthetic_custom_hygiene"


def _detect_gen2_recipe(card, note_text, prompt_txt, core_txt, sub_txt, docs_txt, target_files, meta):
    """Detect the retired 2026-12-17 Gen-2 factory recipe (task6/task22/task23/task4 pattern):
    Policy PDF with required forecasts + 3 disjoint simulated streams each hiding 1 estimator trick +
    cutover/SQLite/Provisional-vs-Ratified wrapper + ratified tier/ceiling table + JSON/CSV + XLSX."""
    tells = []
    sk = (card or {}).get("skeleton") or {}
    fn_low = [f.lower() for f in target_files]
    blob = (
        str((card or {}).get("driver") or "") + "\n"
        + str((card or {}).get("stump") or "") + "\n"
        + _section(note_text, "Independent steps") + "\n"
        + _section(note_text, "Build brief") + "\n"
        + sub_txt[:4500] + "\n"
        + docs_txt[:6000]
    ).lower()

    # Tell 1: Synthetic policy/governance PDF enumerating 3 target forecasts/quantities
    has_policy_pdf = any(
        f.endswith(".pdf") and any(w in f for w in ("policy", "standard", "directive", "charter", "governance", "schedule"))
        for f in fn_low
    )
    has_numbered_3_targets = bool(re.search(
        r"(?:section\s+3\.1.{0,500}section\s+3\.2.{0,500}section\s+3\.3|"
        r"section\s+2\.1.{0,500}section\s+2\.2.{0,500}section\s+2\.3|"
        r"4\.\s+[\w\s-]{4,50}.{0,400}5\.\s+[\w\s-]{4,50}.{0,400}6\.\s+[\w\s-]{4,50}|"
        r"required\s+forecasts|target\s+202\d\s+\w+\s+quantities|workstream\s+reliability\s+targets|statutory\s+ranking\s+criterion)",
        blob, re.S,
    ))
    if has_policy_pdf and has_numbered_3_targets:
        tells.append("policy_pdf_required_forecasts")

    # Tell 2: 3 disjoint streams each decided by an estimator/identification trick (>=2 model-choice steps)
    skinds = sk.get("step_kinds") or []
    trick_terms = re.findall(
        r"\b(?:blind\s+deconvolution|non-minimum-phase|warped-fpca|feynman-kac|killed-generator|killed-ou|"
        r"invariant\s+causal\s+prediction|latent-regime\s+prior-shift|tail[- ]copula|shared-volatility|"
        r"minimum-volume\s+(?:enclosing\s+)?simplex|power-law\s+(?:network|karst)\s+tomography|directlingam|"
        r"non-gaussian\s+pml|cumulant\s+gmm|heckman.{0,15}wooldridge|robins\s+(?:longitudinal\s+)?g-(?:formula|method)|"
        r"proximal\s+negative[- ]control|slutsky\s+asymmetry|choo-siow|notch\s+bunching|storage\s+euler|"
        r"sobi\s+unmixing|operator-level\s+statistical|inverse\s+problem|spectral\s+factorization)\b",
        blob,
    )
    has_3_disjoint_streams = bool(re.search(
        r"(?:three|3)\s+(?:completely\s+)?(?:disjoint|independent)\s+(?:operator-level\s+|environmental\s+|simulated\s+|operational\s+|statistical\s+)?(?:archives?|streams?|pillars?|workstreams?)",
        blob,
    ))
    if (skinds.count("model_or_estimator_choice") >= 2) or (len(set(trick_terms)) >= 3) or (has_3_disjoint_streams and len(set(trick_terms)) >= 2):
        tells.append("three_disjoint_estimator_tricks(%d_terms)" % len(set(trick_terms)))

    # Tell 3: Gen-2 Layer-1 wrapper (unit/basis cutover + SQLite + Provisional-vs-Ratified / FINALIZED restatement)
    l1_blob = (" ".join(card.get("layer1") or []) + "\n" + " ".join(fn_low) + "\n" + docs_txt[:4000]).lower()
    has_cutover = bool(re.search(r"\b(?:cutover|unit\s+transition|deci-|reporting[- ]basis|firmware\s+v1)\b", l1_blob))
    has_sqlite = any(f.endswith((".sqlite", ".db", ".sqlite3")) for f in fn_low) or ("sqlite" in l1_blob)
    has_prov_rat = bool(re.search(r"\b(?:provisional[_a-z0-9]*|ratified[_a-z0-9]*|superseded_prelim|finalized\s+audit)\b", l1_blob))
    if sum([has_cutover, has_sqlite, has_prov_rat]) >= 3:
        tells.append("gen2_layer1_cutover_sqlite_provisional")

    # Tell 4: Ratified tier/band/ceiling table in auxiliary XLSX workbook
    has_param_xlsx = any(
        f.endswith(".xlsx") and any(w in f for w in ("parameter", "track", "schedule", "tariff", "envelope", "tier"))
        for f in fn_low
    )
    has_tier_table = bool(re.search(
        r"(?:tier-?1.{0,120}tier-?2.{0,120}tier-?3|"
        r"ratified\s+(?:november|october|december|202\d)\s+\w*\s*(?:track|tier|schedule|parameter)|"
        r"base\s+tranche.{0,100}expansion|cp-0.{0,80}cp-1.{0,80}cp-2|"
        r"annual\s+sla\s+(?:risk|loss)\s+(?:ceiling|exposure))",
        blob, re.S,
    ))
    if has_param_xlsx and has_tier_table:
        tells.append("ratified_tier_table_combine")

    # Tell 5: Multi-world synthetic simulator architecture in core.py (simulate_world1/2/3 or round grid + N(0,1))
    world_sim_defs = re.findall(r"\bdef\s+(?:simulate|gen|generate)_(?:world|stream|step|archive|pillar)\s*[123]\b", core_txt or "")
    is_synth, _ = _is_pure_synthetic(card, note_text, meta)
    has_std_norm_grid = bool(core_txt and re.search(r"\b(?:mu\s*=\s*0\.0|sd_stat\s*=\s*1\.0)\b", core_txt) and re.search(r"\b(?:20000|1600|40000|42000)\b", core_txt))
    if len(set(world_sim_defs)) >= 2 or (is_synth and has_std_norm_grid):
        tells.append("disjoint_synthetic_world_simulators")

    # Tell 6: JSON/CSV + XLSX mandate deliverable packaging (only adds weight alongside >=2 core Gen-2 tells)
    deliv_exts = "+".join(sorted({Path(d).suffix.lower().lstrip(".") for d in ((card or {}).get("deliverables") or []) if Path(d).suffix}))
    if len(tells) >= 2 and deliv_exts in ("csv+xlsx", "json+xlsx", "csv+py+xlsx", "json+pptx+xlsx", "json+py+xlsx"):
        tells.append("mandate_json_csv_xlsx_pack(%s)" % deliv_exts)

    return tells


def _check_combo_honesty(card, note_text, sub_txt, core_txt):
    """Detect combination_structure label gaming (e.g., declaring single_figure_and_uncertainty_bound on a multiplicative tier-band call with no CI test)."""
    sk = (card or {}).get("skeleton") or {}
    combo = sk.get("combination_structure") or ""
    if not combo:
        return []
    hits = []
    comb_blob = (
        str((card or {}).get("driver") or "") + "\n"
        + _section(note_text, "Independent steps") + "\n"
        + _section(sub_txt, "Combine") + "\n"
        + sub_txt[:1500]
    ).lower()
    if combo == "single_figure_and_uncertainty_bound":
        has_uncertainty_test = bool(re.search(
            r"\b(?:confidence\s+interval|prediction\s+interval|uncertainty\s+bound|95%\s*(?:ci|interval|bound)|"
            r"90%\s*(?:ci|interval|bound)|standard\s+error|clustered\s+se|upper\s+bound.{0,40}ceiling|"
            r"lower\s+bound.{0,40}floor|entire\s+interval\s+(?:clears|above|below))\b",
            comb_blob,
        ))
        has_mult_tier = bool(re.search(
            r"(?:tier-?1.{0,120}tier-?2|compute_peak_factor|\*\s*p_stat\s*\*|annual_sla_exposure\w*\s*=\s*\d)",
            comb_blob, re.S,
        ))
        if has_mult_tier and not has_uncertainty_test:
            hits.append("declares single_figure_and_uncertainty_bound without an uncertainty-bound decision test while combining multiplicative factors against tier lines")
    return hits


def _infer_unit_grain(card, note_text, prompt_txt):
    """Classify the structural decision unit grain."""
    sk = (card or {}).get("skeleton") or {}
    combo = sk.get("combination_structure") or ""
    form = sk.get("decision_form") or ""
    blob = (
        (prompt_txt or "") + "\n"
        + str((card or {}).get("niche") or "") + "\n"
        + str((card or {}).get("driver") or "") + "\n"
        + _section(note_text, "Independent steps")[:1500]
    ).lower()

    if combo == "single_figure_and_uncertainty_bound" or form in ("certify_figure_against_line", "act_if_interval_clears_line"):
        return "system_macro_figure"
    if combo == "policy_dial_or_rule_optimization" or form in ("dial_or_cap_setting", "monitoring_rule_with_alerts"):
        return "policy_dial_or_rule"
    if combo == "multi_period_trajectory_or_timing" or form in ("forecast_figure_with_range", "timing_or_schedule_choice"):
        return "multi_period_timeline"
    if combo == "counterfactual_or_program_verdict" or form in ("go_hold_stop_on_figure", "banded_call_on_figure", "pick_one_of_few_options"):
        return "single_program_or_option_choice"
    if combo == "root_cause_reconciled_bridge" or form == "ranked_causes_bridge":
        return "aggregate_cause_bridge"
    if combo == "entity_or_schema_conformance_audit" or form == "reconciled_record_or_table":
        return "conformed_entity_table"
    if re.search(r"\b(?:five|six|seven|eight|nine|ten|twelve|\d+)\s+(?:[\w/-]+\s+){0,3}(?:districts?|regions?|corridors?|zones?|desks?|branches?|lines?|loops?|counties|provinces|cells|sleeves|areas|books)\b", blob):
        return "multi_unit_panel"
    return form or "other"


def _structural_vector(card, note_text="", prompt_txt="", target_files=(), core_txt="", sub_txt="", docs_txt="", meta=None):
    sk = (card or {}).get("skeleton") or {}
    combo = sk.get("combination_structure") or "undeclared"
    form = sk.get("decision_form") or "unknown"
    delivs = "+".join(sorted({Path(d).suffix.lower().lstrip(".") for d in ((card or {}).get("deliverables") or []) if Path(d).suffix})) or "unknown"
    tells = _extract_cleaning_tells(card, note_text, target_files)
    is_synth, synth_why = _is_pure_synthetic(card, note_text, meta or {})
    clean_arch = _classify_cleaning_archetype(card, note_text, target_files, tells, is_synth)
    gen2_tells = _detect_gen2_recipe(card, note_text, prompt_txt, core_txt, sub_txt, docs_txt, target_files, meta or {})
    p_hits = _check_parallel_channels(card, note_text, prompt_txt, core_txt, sub_txt)
    if p_hits:
        recipe_fam = "gen1_additive_channels"
    elif len(gen2_tells) >= 3:
        recipe_fam = "gen2_policy_3stream_synth"
    elif not is_synth:
        recipe_fam = "real_data_empirical"
    else:
        recipe_fam = "synthetic_other"
    return {
        "combination_structure": combo,
        "decision_form": form,
        "unit_grain": _infer_unit_grain(card, note_text, prompt_txt),
        "input_format_mix": _extract_input_formats(note_text, target_files),
        "deliverable_set": delivs,
        "cleaning_archetype": clean_arch,
        "recipe_family": recipe_fam,
        "cleaning_tells": tells,
        "gen2_tells": gen2_tells,
        "is_pure_synthetic": is_synth,
        "synthetic_reason": synth_why,
    }


def _check_parallel_channels(card, note_text, prompt_txt, core_txt, sub_txt):
    """Detect per-unit parallel additive channels (thresholded, capped, budgeted, OR ranked)."""
    sk = (card or {}).get("skeleton") or {}
    combo = sk.get("combination_structure") or ""
    hits = []
    if combo == "additive_channels_vs_unit_threshold":
        hits.append("skeleton.combination_structure=additive_channels_vs_unit_threshold")

    comb_sec = _section(note_text, "Independent steps") + "\n" + _section(note_text, "Stump core")
    blob = (prompt_txt + "\n" + str((card or {}).get("driver") or "") + "\n" + comb_sec + "\n" + sub_txt[:3500]).lower()

    if re.search(
        r"\b(?:e_?tot\s*=\s*e1\s*\+\s*e2\s*\+\s*e3|"
        r"c_?tot\s*=\s*c1\s*\+\s*c2\s*\+\s*c3|"
        r"e1\s*\+\s*e2\s*\+\s*e3(?:\s*\+\s*e4)?|"
        r"c1\s*\+\s*c2\s*\+\s*c3(?:\s*\+\s*c4)?|"
        r"l1\s*\+\s*l2\s*\+\s*l3(?:\s*\+\s*l4)?|"
        r"r1\s*\+\s*r2\s*\+\s*r3(?:\s*\+\s*r4)?)",
        blob,
    ):
        hits.append("explicit_e1_plus_e2_plus_e3_sum")

    if re.search(
        r"(?:three|four|3|4)\s+(?:mutually\s+exclusive\s+|disjoint\s+|independent\s+|parallel\s+|additive\s+){1,2}"
        r"(?:channels?|streams?|subsystems?|components?|rates?|layers?)\b.{0,180}"
        r"\b(?:sum(?:med|ming)?|additive|total\s+(?:eue|loss|saidi|burden|exposure|risk|error|rate|cost|overrun))",
        blob, re.S,
    ) or re.search(
        r"(?:exact\s+)?(?:unrounded\s+)?additive\s+sum\s+of\s+(?:three|four|3|4)\s+(?:mutually\s+exclusive|disjoint|independent|parallel)?",
        blob,
    ):
        hits.append("parallel_additive_channels_prose")

    if core_txt and re.search(
        r"\be1\[[^\]]+\]\s*\+\s*e2\[[^\]]+\]\s*\+\s*e3\[[^\]]+\]|"
        r"\bc1\[[^\]]+\]\s*\+\s*c2\[[^\]]+\]\s*\+\s*c3\[[^\]]+\]|"
        r"\b(?:e1|c1|ch1|s1)_by_\w+\[[^\]]+\]\s*\+\s*(?:e2|c2|ch2|s2)_by_\w+\[[^\]]+\]\s*\+\s*(?:e3|c3|ch3|s3)_by_\w+\[[^\]]+\]",
        core_txt,
    ):
        hits.append("core_py_per_unit_channel_sum")

    return hits


def _check_closeout_scaffold(note_text, sub_txt, golden_sheets):
    """Detect F1/F2/F3 scaffold, drop-one lattice, and Cartesian method grid in deliverables/writeup/brief."""
    hits = []
    brief = _section(note_text, "Build brief")

    tab_blob = " | ".join(golden_sheets).lower() + "\n" + brief.lower()
    bad_tabs = re.findall(
        r"\b(?:falsification|method\s+grid|drop[- ]one|robustness\s*&\s*routes|route\s+comparisons|"
        r"variant\s+battery|step\s*1\b.{0,40}\bstep\s*2\b.{0,40}\bstep\s*3\b|archive\s+validation)\b",
        tab_blob,
    )
    if bad_tabs:
        hits.append("boilerplate_golden_tabs(%s)" % ", ".join(sorted(set(bad_tabs))[:4]))

    if sub_txt:
        if re.search(r"\bF1\b.{0,300}\bF2\b.{0,300}\bF3\b", sub_txt, re.S):
            hits.append("f1_f2_f3_in_submission_md")
        if re.search(
            r"\b(?:cartesian|drop-one|leave-one-out\s+lattice|method\s+grid|"
            r"0\s*/\s*\d[\d,]*\s+(?:cartesian\s+)?flips|\d[\d,]*\s+cartesian\s+combinations)\b",
            sub_txt, re.I,
        ):
            hits.append("drop_one_or_cartesian_in_submission_md")

    ref_match = re.search(r"^Referee:\s*(.+)$", note_text, re.M)
    if ref_match and re.search(r"\bF1\b.{0,220}\bF2\b.{0,220}\bF3\b", ref_match.group(1)):
        rc = _section(note_text, "Results chain")
        if re.search(r"\bF1\s*[-–to]+\s*F[34]\b|\bF1,\s*F2,\s*F3\b", rc):
            hits.append("uniform_f123_results_chain_step")

    return hits


def _check_rubric_balance(note_text, tdir):
    """Verify step share sum == 100 and >=2 hard steps carry enough weight to land <=45."""
    findings = []
    ind = _section(note_text, "Independent steps")
    shares = []
    hard_shares = []
    for line in ind.splitlines():
        if line.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", line.strip()):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 5 and re.search(r"independent\s+step|step\s*\d", cells[0], re.I):
                m_sh = re.search(r"(\d+(?:\.\d+)?)", cells[4])
                if m_sh:
                    sh = float(m_sh.group(1))
                    shares.append(sh)
                    if "hard" in cells[1].lower():
                        hard_shares.append(sh)
    if shares:
        tot = sum(shares) + 15.0 + 10.0
        if len(hard_shares) < 2:
            findings.append((
                "BLOCK", "template.rubric_balance",
                "fewer than 2 hard independent steps (%d found): client bar requires >=2 hard steps" % len(hard_shares),
                "design at least 2 deeply engineered, genuinely novel hard steps"
            ))
        elif len(hard_shares) >= 2:
            two_smallest_hard = sum(sorted(hard_shares)[:2])
            miss_two_raw = (sum(shares) + 10.0) - two_smallest_hard
            miss_two_pct = 100.0 * miss_two_raw / max(tot, 1.0)
            if len(hard_shares) >= 4:
                three_smallest_hard = sum(sorted(hard_shares)[:3])
                miss_three_pct = 100.0 * ((sum(shares) + 10.0) - three_smallest_hard) / max(tot, 1.0)
                if miss_two_pct > 49.0 or miss_three_pct > 35.5:
                    findings.append((
                        "BLOCK", "template.rubric_balance",
                        "4+ hard steps: missing 2 lightest hard steps (%.1f pts) + REC leaves %.1f%% (limit <= 49.0%%) or 3 lightest leaves %.1f%% (limit <= 35.5%%)"
                        % (two_smallest_hard, miss_two_pct, miss_three_pct),
                        "balance 4 hard steps evenly (e.g. 19/19/19/18 or 17.5x4) or concentrate weight on 3 hard steps (25/25/25)"
                    ))
            elif miss_two_pct > 45.5:
                findings.append((
                    "BLOCK", "template.rubric_balance",
                    "missing the two lightest hard steps (%.1f pts) + REC (15) leaves %.1f%%/100 (> 45 bar)"
                    % (two_smallest_hard, miss_two_pct),
                    "concentrate weight on 2-3 high-quality independent steps (e.g. 27/27/21 or 25/25/25) so any 2 hard misses land <= 35-45"
                ))
        if abs(tot - 100.0) > 1.5:
            findings.append((
                "WARN", "template.rubric_balance",
                "step shares (%.1f) + REC (15) + IF (10) = %.1f (expected 100.0; avoid 95-vs-100 denominator drift)"
                % (sum(shares), tot),
                "set Independent steps shares to sum to 75.0 exactly (e.g. 25/25/25, 28/27/20, or 19/19/19/18)"
            ))
    return findings


def _read_pdf_text(path, limit=40000):
    """Best-effort PDF text extraction without hard external dependencies."""
    try:
        import pypdf
        reader = pypdf.PdfReader(str(path))
        chunks = [p.extract_text() or "" for p in reader.pages[:20]]
        return "\n".join(chunks)[:limit]
    except Exception:
        pass
    try:
        import fitz
        doc = fitz.open(str(path))
        chunks = [doc[i].get_text() for i in range(min(len(doc), 20))]
        doc.close()
        return "\n".join(chunks)[:limit]
    except Exception:
        pass
    try:
        import pdfplumber
        with pdfplumber.open(str(path)) as pdf:
            chunks = [(p.extract_text() or "") for p in pdf.pages[:20]]
            return "\n".join(chunks)[:limit]
    except Exception:
        return ""


_SYNTH_META_RE = re.compile(
    r"\b(?:synthetic|simulated\s+(?:operational|historical|market|grid|hospital|bank|transit|agency|archive|dataset|panel|telemetry|records?|belgian|polish|dutch|french|german|uk|us|regional|local|utility|power|energy|water|rail|freight|fleet|claims|billing|network)|"
    r"process\s+simulation|process\s+model|author[- ]generated|task-internal\s+simulated|"
    r"deterministic\s+process\s+simulation|"
    r"generated\s+(?:by|from)\s+[^\n]*(?:pack|build|core|generator)\.py)\b",
    re.I,
)

_REAL_PUBLIC_RE = re.compile(
    r"(?:https?://|\.(?:gov|edu|eu|int|org)\b|\b(?:eia|ferc|entso-?e|elia|ofgem|census|bls|edgar|sec\s+filing|"
    r"cms\b|noaa|eurostat|usgs|faa|bts|oecd|world\s+bank|uk\s+ons|ons\b|nhes|fred\b|epa\b|fda\b|cdc\b|"
    r"treasury\.gov|open\s+data\s+portal|public[- ]use\s+microdata|public\s+domain|statbel|rte\b|smard|aemo|ercot|caiso|pjm|nyiso|miso|nord\s+pool)\b)",
    re.I,
)

_SYNTH_NOTE_RE = re.compile(
    r"(?:^\s*source\s*:\s*(?:generated|synthetic|simulated)\b|"
    r"\bgenerat(?:e|es|ed|ing)\s+(?:synthetic|simulated)\s+(?:data|records|panels?|streams?|observations|logs?|feeds?|series)\b|"
    r"\bsynthetic\s+(?:data|panel|records|dataset|archive|operational\s+simulation|dgp)\b|"
    r"\bdata[- ]generating\s+process\s+(?:generates?|draws?|simulates?)\b)",
    re.I | re.M,
)

_PACK_RNG_RE = re.compile(
    r"\b(?:rng|np\.random|random)\.(?:normal|lognormal|poisson|gamma|binomial|negative_binomial|exponential|"
    r"laplace|beta|chisquare|multivariate_normal|weibull|pareto|standard_t|standard_normal|uniform|choice|integers)\s*\(",
)

_EMPIRICAL_EXTS = {".csv", ".tsv", ".xlsx", ".xls", ".sqlite", ".db", ".sqlite3", ".json", ".jsonl", ".ndjson", ".parquet"}

_CONTEST_PATTERNS = [
    (
        "rule_file_holdout_or_cv_contest",
        re.compile(
            r"(?:select|choose|adopt|accept|pick|rank|adjudicate|judge).{0,140}"
            r"\b(?:lowest|smallest|minimum|minimiz(?:e|ing))\s+(?:[\w\-]+\s+){0,7}"
            r"(?:hold[- ]?out|out[- ]of[- ]sample|out[- ]of[- ]time|validation|test|cross[- ]validation|\d+-fold\s+cv)\s+"
            r"(?:[\w\-]+\s+){0,6}(?:rmse|mae|mape|brier|deviance|log[- ]?loss|nll|error|bic|aic)",
            re.I | re.S,
        ),
    ),
    (
        "fixed_temporal_holdout_governs",
        re.compile(
            r"\b(?:fixed\s+temporal\s+hold[- ]?out\s+governs|"
            r"lowest\s+(?:locked\s+)?(?:calendar[- ]year\s+)?20\d\d\s+(?:out[- ]of[- ]sample\s+)?(?:rmse|mape|brier|mae|deviance)|"
            r"lowest\s+bic\s+and\s+lowest\s+\d+-fold|"
            r"within\s+one\s+(?:paired\s+)?(?:standard\s+error|se)\s+of\s+the\s+lowest.{0,50}(?:rmse|mape|error)|"
            r"model_selection_standard\s*:|"
            r"selection_rule\s*=\s*[^\n]*(?:rmse|mape|brier|bic|holdout)|"
            r"select(?:ed|ing)?\s+strictly\s+by\s+lowest\s+(?:[\w\-]+\s+){0,6}(?:rmse|mape|brier|deviance|log[- ]?loss|bic|mae)|"
            r"lowest\s+held[- ]?out\s+20\d\d\s+[\w\-\s]{0,40}(?:rmse|mape|brier|error))",
            re.I | re.S,
        ),
    ),
    (
        "penalized_ic_or_diagnostic_model_race",
        re.compile(
            r"\b(?:selected\s+to\s+minimize\s+penalized\s+residual\s+error|"
            r"panel\s+information\s+criterion\s+and\s+residual\s+root[- ]mean[- ]squared\s+error|"
            r"adjudicate\s+strictly\s+on\s+the\s+[^\n]{0,60}temporal\s+hold[- ]?out)",
            re.I | re.S,
        ),
    ),
]


def _check_planted_model_race_generated(card, note_text, meta_obj=None, pack_txt=""):
    """Check Q1 of 2026-12-17 client policy: did author code generate deciding outcome columns?"""
    hits = []
    sk_spine = (card or {}).get("spine") or {}
    spine_src = str(sk_spine.get("source") or "").strip()
    if re.match(r"^(?:generated|synthetic|simulated)\b", spine_src, re.I):
        hits.append("card.spine.source=%s" % spine_src)

    # Check metadata.json provenance if available (handles both dict and list 'files' layouts)
    if isinstance(meta_obj, dict):
        top_src = str(meta_obj.get("source") or "")
        if top_src and _SYNTH_META_RE.search(top_src):
            hits.append("metadata.source_declares_synthetic")
        distractors = set(meta_obj.get("distractor_files") or [])
        files_meta = meta_obj.get("files") or {}
        file_entries = []
        if isinstance(files_meta, dict):
            file_entries = list(files_meta.items())
        elif isinstance(files_meta, list):
            for item in files_meta:
                if isinstance(item, dict):
                    fn = str(item.get("file") or item.get("filename") or item.get("name") or item.get("path") or "")
                    if fn:
                        if str(item.get("role") or "").lower() == "distractor":
                            distractors.add(fn)
                        file_entries.append((fn, item))
        if file_entries:
            synth_emp = []
            real_emp = []
            for fname, info in file_entries:
                if fname in distractors:
                    continue
                ext = Path(fname).suffix.lower()
                if ext not in _EMPIRICAL_EXTS:
                    continue
                if isinstance(info, dict):
                    blob = " ".join(str(info.get(k) or "") for k in ("source", "creation_method", "license", "notes", "provenance"))
                else:
                    blob = str(info or "")
                is_syn = bool(_SYNTH_META_RE.search(blob))
                is_real = bool(_REAL_PUBLIC_RE.search(blob)) and not is_syn
                if is_syn:
                    synth_emp.append(fname)
                elif is_real:
                    real_emp.append(fname)
            if synth_emp and real_emp:
                hits.append("partial_synthetic_deciding_streams(%d synthetic vs %d real: %s)" % (
                    len(synth_emp), len(real_emp), ", ".join(sorted(synth_emp)[:3])))
            elif synth_emp:
                hits.append("metadata_empirical_files_simulated(%d files: %s)" % (
                    len(synth_emp), ", ".join(sorted(synth_emp)[:3])))

    # Check DESIGN_NOTE.md (catches synthetic designs at Stage 2 before metadata.json exists)
    if note_text:
        head_and_brief = note_text[:4000] + "\n" + _section(note_text, "Build brief") + "\n" + _section(note_text, "Stump core")
        if _SYNTH_NOTE_RE.search(head_and_brief):
            hits.append("design_note_declares_generated_or_synthetic_data")

    # Check pack.py / build.py generating outcome columns with RNG
    if pack_txt and _PACK_RNG_RE.search(pack_txt):
        hits.append("pack_py_synthesizes_data_with_rng")

    return hits


def _check_planted_model_race_contest(doc_blobs, note_text="", sub_txt=""):
    """Check Q2 of 2026-12-17 client policy: does a rule file or reference prescribe a model contest?"""
    hits = []
    seen = set()
    for label, text in doc_blobs:
        if not text:
            continue
        for pname, pat in _CONTEST_PATTERNS:
            if pat.search(text):
                key = (label, pname)
                if key not in seen:
                    seen.add(key)
                    hits.append("%s:%s" % (label, pname))
    for label, text in (("DESIGN_NOTE", _section(note_text, "Build brief") + "\n" + _section(note_text, "Pinning list")),
                        ("submission.md", sub_txt[:8000] if sub_txt else "")):
        if not text:
            continue
        for pname, pat in _CONTEST_PATTERNS:
            if pat.search(text):
                key = (label, pname)
                if key not in seen:
                    seen.add(key)
                    hits.append("%s:%s" % (label, pname))
    return hits


def evaluate(task_arg, enforce_all=False):
    tdir = _task_dir(task_arg)
    task = tdir.name
    all_cards = skeleton.load_cards()
    card = next((c for c in all_cards if c.get("task") == task), None)
    pstat = skeleton.pipeline_statuses()
    status = pstat.get(task, "")
    appr = skeleton.approved_set()

    note_txt = _read_text(tdir / "DESIGN_NOTE.md")
    prompt_txt = _read_text(tdir / "prompt.txt")
    core_txt = _read_text(tdir / "generator" / "core.py")
    pack_txt = _read_text(tdir / "generator" / "pack.py") + "\n" + _read_text(tdir / "generator" / "build.py")
    docs_txt = _read_text(tdir / "generator" / "docs.py")
    sub_txt = _read_text(tdir / "submission.md")
    meta = _read_json(tdir / "metadata.json")
    meta_obj = meta if meta else None

    target_files = _target_files_of(tdir)
    target_doc_blobs = []
    if (tdir / "target").is_dir():
        for f in sorted((tdir / "target").rglob("*")):
            if not f.is_file():
                continue
            ext = f.suffix.lower()
            if ext in (".md", ".txt", ".yaml", ".yml", ".xml", ".html", ".htm", ".ini", ".conf"):
                target_doc_blobs.append((f.name, _read_text(f, 40000)))
            elif ext == ".json" and f.stat().st_size <= 200000:
                target_doc_blobs.append((f.name, _read_text(f, 40000)))
            elif ext == ".pdf":
                target_doc_blobs.append((f.name, _read_pdf_text(f, 40000)))
    elif (tdir / "target.zip").is_file():
        try:
            with zipfile.ZipFile(tdir / "target.zip") as zf:
                for info in zf.infolist():
                    if info.is_dir() or info.filename.startswith("__MACOSX"):
                        continue
                    fname = Path(info.filename).name
                    ext = Path(fname).suffix.lower()
                    if ext in (".md", ".txt", ".yaml", ".yml", ".xml", ".html", ".htm", ".ini", ".conf") or (ext == ".json" and info.file_size <= 200000):
                        target_doc_blobs.append((fname, zf.read(info).decode("utf-8", "ignore")[:40000]))
        except Exception:
            pass
    if docs_txt:
        target_doc_blobs.append(("generator/docs.py", docs_txt[:40000]))

    golden_sheets = []
    if (tdir / "golden").is_dir():
        for xf in sorted((tdir / "golden").glob("*.xlsx")):
            golden_sheets.extend(_xlsx_sheets(xf))

    drawn = str((card or {}).get("drawn") or "")[:10]
    is_appr = bool(card and (task, skeleton.arch_num(card.get("architecture"))) in appr)
    is_retired = status in ("APPROVED", "RETIRED")
    enforce = enforce_all or (not is_appr and not is_retired and (not drawn or drawn >= ENFORCE_FROM))
    enforce_gen2 = enforce_all or (not is_appr and not is_retired and (not drawn or drawn >= ENFORCE_GEN2_FROM))
    enforce_race = enforce_all or (not is_appr and not is_retired and (not drawn or drawn >= PLANTED_RACE_FROM))

    findings = []

    def add(level, rule, msg, fix="", cutover_gen2=False):
        active = enforce_gen2 if cutover_gen2 else enforce
        cutoff = ENFORCE_GEN2_FROM if cutover_gen2 else ENFORCE_FROM
        if not active and level == "BLOCK":
            level = "WARN"
            msg += " (grandfathered pre-%s or settled status %s)" % (cutoff, status or "approved")
        findings.append({"level": level, "rule": rule, "msg": msg, "fix": fix})

    def add_race(level, rule, msg, fix=""):
        if not enforce_race and level == "BLOCK":
            level = "WARN"
            if is_appr or is_retired:
                msg += " (grandfathered settled status %s)" % (status or "approved")
            else:
                msg += " (RED FLAG pre-%s live build: review/rebuild on real public data before submitting)" % PLANTED_RACE_FROM
        findings.append({"level": level, "rule": rule, "msg": msg, "fix": fix})

    if card is None:
        add("BLOCK", "template.missing_card",
            "no fingerprint card at .claude/skills/fingerprint/cards/%s.json" % task,
            "register the card via guard.py register before leaving stage 2")
        return {"task": task, "enforce": enforce, "vector": {}, "nearest": [], "findings": findings}

    # 1. Gen-1 Parallel additive channels check
    p_hits = _check_parallel_channels(card, note_txt, prompt_txt, core_txt, sub_txt)
    if p_hits:
        add("BLOCK", "template.parallel_channels",
            "reuses retired parallel additive-channel topology (%s): client audit 2026-12-13 bans summing 3-4 parallel channels per unit (whether thresholded, capped, budgeted, or ranked)"
            % "; ".join(p_hits),
            "redesign around a genuinely non-additive combination structure (ratio/product, policy dial/threshold optimization, single system figure + uncertainty bound, schedule/queue dispatch, counterfactual Go/Hold/Stop, multi-period trajectory, or root-cause bridge)")

    # 2. Gen-1 Boilerplate Layer-1 cleaning opening check
    vec = _structural_vector(card, note_txt, prompt_txt, target_files, core_txt, sub_txt, docs_txt, meta)
    tells = vec["cleaning_tells"]
    if len(tells) >= 3:
        add("BLOCK", "template.cleaning_boilerplate",
            "stacks %d/4 tells of the retired boilerplate cleaning opening (%s)" % (len(tells), ", ".join(tells)),
            "change the data layout and cleaning role (Michael 2026-12-13): replace boilerplate retries/TEST rows/mixed ISO-DMY/admin CSV distractors with authentic real-data cleaning and linkage judgments")
    elif len(tells) == 2:
        add("WARN", "template.cleaning_boilerplate",
            "uses 2/4 tells of the boilerplate cleaning opening (%s); vary Layer-1 hygiene so tasks do not open the same way" % ", ".join(tells))

    # 3. Closeout scaffold check (F1/F2/F3, drop-one, Cartesian method grid)
    c_hits = _check_closeout_scaffold(note_txt, sub_txt, golden_sheets)
    if c_hits:
        add("BLOCK", "template.closeout_scaffold",
            "carries retired closeout boilerplate (%s): client audit 2026-12-13 explicitly bans closed-archive F1/F2/F3, drop-one lattices, and method grids in deliverables/writeups"
            % "; ".join(c_hits),
            "keep variant/factorial checks strictly inside core.py and DESIGN_NOTE.md; strip F1/F2/F3, drop-one, Cartesian, and Route Comparison tabs/prose from Build brief Goldens, submission.md, and golden XLSX; vary trap verification modes across steps")

    # 4. Gen-2 Policy-PDF + 3-disjoint-simulated-stream-tricks + ratified tier-table recipe check (2026-12-17 ruling)
    gen2_tells = vec["gen2_tells"]
    if len(gen2_tells) >= 3:
        add("BLOCK", "template.gen2_three_stream_recipe",
            "matches %d/6 tells of the retired Gen-2 synthetic factory recipe (%s): client ruling 2026-12-17 (f8e700dc) bans repeating policy-PDF + 3 disjoint simulated estimator-trick streams + ratified tier table"
            % (len(gen2_tells), ", ".join(gen2_tells)),
            "rebuild on real empirical data with genuinely different step kinds (definition/measurement judgment, attribution/causal analysis, decision trade-off; at most 1 model-choice step) and a fresh decision frame",
            cutover_gen2=True)
    elif len(gen2_tells) == 2:
        add("WARN", "template.gen2_three_stream_recipe",
            "carries 2/6 tells of the retired Gen-2 policy-PDF/3-stream recipe (%s); verify the task is not a generator-recovery puzzle"
            % ", ".join(gen2_tells))

    # 5. Real-data provenance gate (2026-12-17 ruling: leave 100% synthetic in the past)
    if vec["is_pure_synthetic"]:
        add("BLOCK", "template.synthetic_pack_retired",
            "100%% synthetic/simulated pack retired on draws >= %s (%s): client ruling 2026-12-17 requires real empirical/public data with real mess where cleaning, linking, and definition choices are defensible judgments"
            % (ENFORCE_GEN2_FROM, vec["synthetic_reason"]),
            "ground the primary archives in real public/empirical datasets (citing publisher, URL/ID, pull date, and license in metadata.json and card.spine.source) rather than simulating pure synthetic arrays",
            cutover_gen2=True)

    # 6. Combination structure honesty check (prevents label gaming like calling a multiplicative tier rule 'single_figure_and_uncertainty_bound')
    hon_hits = _check_combo_honesty(card, note_txt, sub_txt, core_txt)
    if hon_hits:
        add("BLOCK", "template.combo_honesty",
            "combination_structure label contradicts actual combine logic (%s)" % "; ".join(hon_hits),
            "declare the honest combination_structure matching the actual combine math (and redesign if it collides with recent/approved builds)",
            cutover_gen2=True)

    # 7. 7-axis structural clone comparison against ALL other live/submitted/approved builds
    compare_axes = ("combination_structure", "decision_form", "unit_grain", "input_format_mix", "deliverable_set", "cleaning_archetype", "recipe_family")
    others_scored = []
    for oc in all_cards:
        ot = oc.get("task")
        if ot == task:
            continue
        ost = pstat.get(ot, "")
        if oc.get("architecture_spent") or ost in ("RETIRED", "RETURNED"):
            continue
        odir = REPO / ot
        onote = _read_text(odir / "DESIGN_NOTE.md", 16000)
        oprompt = _read_text(odir / "prompt.txt", 2000)
        ocore = _read_text(odir / "generator" / "core.py", 12000)
        odocs = _read_text(odir / "generator" / "docs.py", 8000)
        osub = _read_text(odir / "submission.md", 5000)
        ometa = _read_json(odir / "metadata.json")
        otfiles = _target_files_of(odir)
        ovec = _structural_vector(oc, onote, oprompt, otfiles, ocore, osub, odocs, ometa)

        matched = []
        for ax in compare_axes:
            va, vb = vec[ax], ovec[ax]
            if va in ("unknown", "undeclared", "other", "synthetic_other") or vb in ("unknown", "undeclared", "other", "synthetic_other"):
                continue
            if ax == "input_format_mix":
                if _formats_match(va, vb):
                    matched.append(ax)
            elif va == vb:
                matched.append(ax)

        same_combo_form = (
            vec["combination_structure"] not in ("undeclared", "")
            and vec["combination_structure"] == ovec["combination_structure"]
            and vec["decision_form"] == ovec["decision_form"]
        )
        same_gen2_recipe = (
            vec["recipe_family"] == "gen2_policy_3stream_synth"
            and ovec["recipe_family"] == "gen2_policy_3stream_synth"
        )
        odrawn = str(oc.get("drawn") or "")[:10]
        is_o_comm = (ost in ("APPROVED", "SUBMITTED")) or ((ot, skeleton.arch_num(oc.get("architecture"))) in appr)
        others_scored.append({
            "task": ot,
            "arch": skeleton.arch_num(oc.get("architecture")),
            "status": ost or ("APPROVED" if is_o_comm else "LIVE"),
            "drawn": odrawn,
            "committed": is_o_comm,
            "matched_axes": matched,
            "same_combo_form": same_combo_form,
            "same_gen2_recipe": same_gen2_recipe,
            "vector": ovec,
        })

    others_scored.sort(key=lambda e: (-len(e["matched_axes"]), not e["same_combo_form"], not e["same_gen2_recipe"], e["drawn"]), reverse=False)
    recent_by_date = sorted(others_scored, key=lambda e: (e["drawn"], e["task"]), reverse=True)[:4]

    cf_hits = [e for e in others_scored if e["same_combo_form"] and (e["committed"] or e in recent_by_date)]
    if cf_hits:
        who = ", ".join("%s v%s [%s]" % (e["task"], e["arch"], e["status"]) for e in cf_hits[:4])
        add("BLOCK", "template.structural_clone",
            "combination_structure (%s) + decision_form (%s) repeats recent/committed build(s): %s"
            % (vec["combination_structure"], vec["decision_form"], who),
            "pick an unused combination_structure + decision_form pair from skeleton_vocab.json")

    gen2_peers = [e for e in others_scored if e["same_gen2_recipe"] and e["committed"]]
    if gen2_peers:
        who = ", ".join("%s v%s [%s]" % (e["task"], e["arch"], e["status"]) for e in gen2_peers[:4])
        add("BLOCK", "template.structural_clone",
            "repeats the Gen-2 policy-PDF + 3-simulated-streams recipe already committed on: %s" % who,
            "abandon the policy-PDF + 3-simulated-streams recipe and build on real data with mixed step kinds",
            cutover_gen2=True)

    heavy_clones = [e for e in others_scored if len(e["matched_axes"]) >= 4]
    if heavy_clones:
        top = heavy_clones[0]
        add("BLOCK", "template.structural_clone",
            "matches %d/7 structural axes of %s v%s [%s] (%s)"
            % (len(top["matched_axes"]), top["task"], top["arch"], top["status"], ", ".join(top["matched_axes"])),
            "differentiate decision grain, combination topology, input format mix, deliverables, cleaning archetype, and recipe family before Stage 3")

    # 8. Delegate directly to skeleton.py (closed strategies, Fellow-ID banned/alias/slug-clone, step_kinds, RUNS collision, house shell)
    sk_fs = skeleton.findings(card, all_cards, enforce_closed=True, force_strict=enforce_all)
    for f in sk_fs:
        if f["level"] == "BLOCK":
            add("BLOCK", "template.skeleton_guard", "%s: %s" % (f["rule"], f["msg"]), f.get("fix") or "")

    # 9. Rubric balance check
    for lv, rl, msg, fx in _check_rubric_balance(note_txt, tdir):
        add(lv, rl, msg, fx)

    # 10. Format monoculture check
    if vec["input_format_mix"] == "csv_plus_pdf_only":
        add("WARN", "template.format_monoculture",
            "pack uses only flat CSVs + PDF (csv_plus_pdf_only): add a 3rd domain-native format (SQLite .db, JSON/NDJSON, multi-sheet .xlsx agency table, TSV, XML, or plain-text operational log) to diversify data layout")

    # 8a. Planted model race Q1: generated/simulated deciding columns (2026-12-17 client ban)
    gen_hits = _check_planted_model_race_generated(card, note_txt, meta_obj, pack_txt)
    if gen_hits:
        add_race("BLOCK", "template.planted_model_race_generated",
                 "RED FLAG 2026-12-17 (Q1 generated deciding data): %s -- client policy (guidelines/client/planted-model-races-2026-12-17.md) immediately sends back tasks whose deciding columns come from author-generated formulas, even without a holdout rule or with real data as a side gate"
                 % "; ".join(gen_hits),
                 "rebuild on REAL PUBLIC DATA from credible agencies/publishers where the real public records themselves decide the answer, with steps of genuinely different kinds (real-data definition, real cross-record reconciliation gap, at most one process-grounded model step)")

    # 8b. Planted model race Q2: model-selection contest rule in governing docs / design note (2026-12-17 client ban)
    contest_hits = _check_planted_model_race_contest(target_doc_blobs, note_txt, sub_txt)
    if contest_hits:
        add_race("BLOCK", "template.planted_model_race_contest",
                 "RED FLAG 2026-12-17 (Q2 model-selection contest): %s -- client policy (guidelines/client/planted-model-races-2026-12-17.md) immediately sends back tasks that instruct or rely on a lowest holdout RMSE/MAPE/Brier, BIC, CV, or diagnostic-test contest"
                 % "; ".join(contest_hits),
                 "remove the model-selection contest completely and rebuild around real public data where analytical steps follow from how the real process works")

    return {
        "task": task,
        "arch": skeleton.arch_num(card.get("architecture")),
        "drawn": drawn,
        "status": status,
        "enforce": enforce,
        "vector": vec,
        "nearest": others_scored[:3],
        "findings": findings,
    }


def _print_result(res):
    blocks = [f for f in res["findings"] if f["level"] == "BLOCK"]
    warns = [f for f in res["findings"] if f["level"] == "WARN"]
    verdict = "BLOCK" if blocks else ("WARN" if warns else "PASS")
    vec = res.get("vector") or {}
    print("%s  template_check (%s v%s, drawn %s, status %s)" % (
        verdict, res["task"], res.get("arch", "?"), res.get("drawn") or "?", res.get("status") or "?"))
    if vec:
        print("  shape: combo=%s | form=%s | grain=%s | formats=%s | deliv=%s | cleaning=%s | recipe=%s" % (
            vec.get("combination_structure"), vec.get("decision_form"), vec.get("unit_grain"),
            vec.get("input_format_mix"), vec.get("deliverable_set"), vec.get("cleaning_archetype"), vec.get("recipe_family")))
    for n in res.get("nearest") or []:
        print("  nearest: %s v%s [%s] matches %d/7 (%s)" % (
            n["task"], n["arch"], n["status"], len(n["matched_axes"]), ", ".join(n["matched_axes"]) or "none"))
    for f in res["findings"]:
        print("  %-5s %-36s %s" % (f["level"], f["rule"], f["msg"]))
        if f["fix"] and f["level"] == "BLOCK":
            print("        fix: %s" % f["fix"])
    return 1 if blocks else 0


def _selftest():
    print("== template_check.py selftest ==")
    ok = True

    # Probe 1: Self-contained Arch-11 house-template fixture (E1+E2+E3+E4 + boilerplate cleaning + F1-F4/Cartesian + synthetic)
    arch11_card = {
        "task": "probe_arch11", "architecture": 11, "drawn": "2026-12-17",
        "deliverables": ["corridor_summary.csv", "appraisal_model.xlsx"],
        "spine": {"source": "generated"},
        "layer1": [
            "mixed ISO YYYY-MM-DD and DD/MM/YYYY dates",
            "exact batch retry duplicate rows",
            "TEST and CANCELLED status rows",
            "two unlabelled operational distractors: fleet_fuel.csv and facilities_lease.csv",
        ],
        "skeleton": {
            "decision_form": "set_over_threshold",
            "combination_structure": "additive_channels_vs_unit_threshold",
            "answer_pattern": "naive_set_swaps_members",
            "lessons": ["state_dependent_observation_intensity"],
        },
    }
    arch11_note = (
        "Source: generated\n"
        "## Stump core\nE_tot = E1 + E2 + E3 + E4 summed across 8 corridors.\n"
        "## Build brief\nGoldens: appraisal_model.xlsx (Step1, Step2, Step3, Falsification, Method Grid)\n"
    )
    p1 = _check_parallel_channels(arch11_card, arch11_note, "", "tot = e1[u] + e2[u] + e3[u]", "")
    t1 = _extract_cleaning_tells(arch11_card, arch11_note, ["fleet_fuel.csv", "facilities_lease.csv"])
    c1 = _check_closeout_scaffold(arch11_note, "F1 .. F2 .. F3 and 0/2,401 Cartesian flips", ["Step1", "Step2", "Step3", "Falsification"])
    r1_gen = _check_planted_model_race_generated(arch11_card, arch11_note, None, "y = rng.normal(0, 1, 100)")
    g1 = bool(p1) and len(t1) >= 3 and bool(c1) and bool(r1_gen)
    ok &= g1
    print("  %s  Arch-11 house-template + generated fixture caught -> parallel=%s, clean=%d/4, closeout=%s, gen=%d" % (
        "PASS" if g1 else "FAIL", bool(p1), len(t1), bool(c1), len(r1_gen)))

    # Probe 2: task4 v19 (f8e700dc) under strict 2026-12-17 enforcement MUST BLOCK on Gen-2 recipe, synthetic, planted-race Q1, combo honesty, structural clone, and skeleton guard
    r2 = evaluate("task4", enforce_all=True)
    b2 = {f["rule"] for f in r2["findings"] if f["level"] == "BLOCK"}
    need2 = {
        "template.gen2_three_stream_recipe",
        "template.synthetic_pack_retired",
        "template.planted_model_race_generated",
        "template.combo_honesty",
        "template.structural_clone",
        "template.skeleton_guard",
    }
    g2 = need2 <= b2
    ok &= g2
    print("  %s  task4 v19 (f8e700dc) caught under 2026-12-17 rules -> blocks: %s" % ("PASS" if g2 else "FAIL", ", ".join(sorted(b2))))

    # Probe 3: Synthetic Gen-1 ff19f7b8/60f7ae51 clone MUST BLOCK on parallel_channels + cleaning + closeout
    fake_card = {
        "task": "probe_ff19", "architecture": 1, "drawn": "2026-12-13",
        "deliverables": ["ranking.csv", "model.xlsx"],
        "layer1": [
            "exact batch retry duplicates",
            "mixed ISO YYYY-MM-DD and DD/MM/YYYY dates",
            "cancelled test and sandbox rows",
            "two unlabelled distractors: fleet_fuel.csv and office_lease.csv",
        ],
        "skeleton": {
            "decision_form": "set_over_threshold",
            "combination_structure": "additive_channels_vs_unit_threshold",
            "answer_pattern": "naive_set_swaps_members",
            "lessons": ["state_dependent_observation_intensity"],
        },
    }
    p_hits = _check_parallel_channels(fake_card, "C_tot = C1 + C2 + C3 across 7 corridors", "", "", "")
    c_tells = _extract_cleaning_tells(fake_card, "", ["fleet_fuel.csv", "office_lease.csv"])
    cl_hits = _check_closeout_scaffold("## Build brief\nGoldens: model.xlsx (Step1, Step2, Step3, Falsification)", "F1 .. F2 .. F3 and 0/2,401 Cartesian flips", ["Step1", "Step2", "Step3", "Falsification"])
    g3 = bool(p_hits) and len(c_tells) >= 3 and bool(cl_hits)
    ok &= g3
    print("  %s  synthetic Gen-1 ff19f7b8/60f7ae51 clone caught -> parallel=%s, clean=%d/4, closeout=%s" % (
        "PASS" if g3 else "FAIL", bool(p_hits), len(c_tells), bool(cl_hits)))

    # Probe 4: Jaccard format similarity catches 6/7 extension overlap (task4 vs task6 gap)
    g4 = _formats_match("csv+json+pdf+sqlite+tsv+txt+xlsx", "csv+docx+json+pdf+sqlite+tsv+xlsx") and not _formats_match("csv+pdf+xlsx", "json+parquet+sqlite+xml")
    ok &= g4
    print("  %s  Jaccard format matching catches 6/7 overlap and keeps distinct packs apart" % ("PASS" if g4 else "FAIL"))

    # Probe 5: Planted model race (generated formulas + holdout RMSE rule file) MUST BLOCK both 11a and 11b
    race_card = {"task": "probe_race", "drawn": "2026-12-17", "spine": {"source": "generated"}}
    race_meta = {
        "files": {
            "outage_records.csv": {
                "source": "Simulated regional utility archive (process model)",
                "creation_method": "Deterministic process simulation from probe/generator/pack.py",
            }
        }
    }
    race_docs = [
        ("consolidation_standard.yaml", "Select the specification achieving the lowest locked calendar-year 2026 out-of-sample RMSE; fixed temporal hold-out governs strictly."),
    ]
    g5_gen = _check_planted_model_race_generated(race_card, "Source: generated\n", race_meta, "y = rng.normal(0, 1, n)")
    g5_con = _check_planted_model_race_contest(race_docs, "", "")
    g5 = bool(g5_gen) and bool(g5_con)
    ok &= g5
    print("  %s  planted model race (Q1 generated + Q2 holdout contest) caught -> gen=%d, contest=%d" % (
        "PASS" if g5 else "FAIL", len(g5_gen), len(g5_con)))

    # Probe 6: Example 27 hybrid (real public side gate + generated deciding streams, NO contest) MUST BLOCK 11a (both dict and list metadata shapes)
    ex27_card = {"task": "probe_ex27", "drawn": "2026-12-17", "spine": {"source": "public"}}
    ex27_meta_dict = {
        "files": {
            "nhes_2019_pfi.csv": {"source": "NCES NHES:2019 Public-Use Microdata (https://nces.ed.gov/nhes)", "license": "Public Domain"},
            "clerical_triage_log.csv": {"source": "Simulated survey operations log (process model)", "creation_method": "Generated by pack.py"},
        }
    }
    ex27_meta_list = {
        "files": [
            {"file": "nhes_2019_pfi.csv", "source": "NCES NHES:2019 Public-Use Microdata (https://nces.ed.gov/nhes)", "license": "Public Domain"},
            {"file": "clerical_triage_log.csv", "source": "Simulated survey operations log (process model)", "creation_method": "Generated by pack.py"},
        ]
    }
    g6_dict = _check_planted_model_race_generated(ex27_card, "", ex27_meta_dict, "err = rng.binomial(1, p)")
    g6_list = _check_planted_model_race_generated(ex27_card, "", ex27_meta_list, "")
    g6 = bool(g6_dict) and any("partial_synthetic_deciding_streams" in h for h in g6_list)
    ok &= g6
    print("  %s  Example 27 hybrid (dict & list metadata shapes) caught -> %s" % (
        "PASS" if g6 else "FAIL", "; ".join(g6_list)))

    # Probe 7: Genuine 2026-12-17 real-public-data mixed-step design (zero generated formulas, zero contest) MUST PASS all checks
    fresh_card = {
        "task": "probe_real_20261217", "architecture": 1, "drawn": "2026-12-17",
        "deliverables": ["hospital_bridge_fy26.xlsx", "reallocation_memo.pptx"],
        "spine": {"file": "cms_hospital_cost_reports_2019_2024.csv", "rows": 28412, "source": "real_public: CMS HCRIS public cost reports (https://www.cms.gov/data-research)"},
        "layer1": [
            "multi-year CMS fiscal year-end overlaps requiring pro-rata calendar alignment across Medicare provider mergers",
            "fuzzy CCN-to-NPI entity linkage across public NPPES and state licensing extracts",
        ],
        "skeleton": {
            "decision_form": "ranked_causes_bridge",
            "combination_structure": "root_cause_reconciled_bridge",
            "answer_pattern": "shortcuts_land_on_distinct_wrong_answers",
            "step_kinds": ["definition_or_measurement_judgment", "reconciliation_or_entity_linkage", "attribution_or_causal_analysis"],
            "lessons": ["support_effect", "instrument_noncompliance", "observation_window_coverage"],
        },
    }
    fresh_note = (
        "## Data provenance\nSource: Real public dataset from CMS HCRIS (https://www.cms.gov/data-research) paired with public state discharge logs.\n"
        "## Build brief\nFiles: cms_hospital_cost_reports_2019_2024.csv, state_discharges_2019_2024.csv, nppes_extract.tsv, merger_notices.pdf, county_demographics.parquet\n"
        "Goldens: hospital_bridge_fy26.xlsx (Executive Bridge, Merger Linkage, Case-Mix Decomposition, Cost Reconciliation), reallocation_memo.pptx\n"
        "## Independent steps\n| Step | Kind | Stumps | Own result | Share |\n|---|---|---|---|---|\n"
        "| Independent step 1: Active hospital universe and fiscal-year boundary definition | hard | S1 | 14.2% net decline | 25.0 |\n"
        "| Independent step 2: Cross-system CCN/NPI merger linkage reconciliation | hard | S2 | 118M USD transferred | 25.0 |\n"
        "| Independent step 3: Case-mix vs unit-cost variance attribution | hard | S3 | 62.4% volume-mix driven | 25.0 |\n"
    )
    fresh_meta = {
        "files": {
            "cms_hospital_cost_reports_2019_2024.csv": {
                "source": "CMS HCRIS Public Cost Reports (https://www.cms.gov/data-research)",
                "pull_date": "2026-12-17",
                "license": "U.S. Government Public Domain",
                "creation_method": "Direct agency release packaged unchanged",
            },
            "state_discharges_2019_2024.csv": {
                "source": "State Department of Health Public Discharge Release (https://health.gov/open-data)",
                "pull_date": "2026-12-17",
                "license": "Public Domain",
                "creation_method": "Direct agency release packaged unchanged",
            },
        }
    }
    fresh_docs = [
        ("merger_notices.pdf", "Reconcile active hospital operating margin changes across 2021-2024 CMS HCRIS filings and state discharge counts using pro-rata fiscal calendar alignment."),
    ]
    f_tfiles = ["cms_hospital_cost_reports_2019_2024.csv", "state_discharges_2019_2024.csv", "nppes_extract.tsv", "merger_notices.pdf", "county_demographics.parquet"]
    f_vec = _structural_vector(fresh_card, fresh_note, "What drove the 2021-2024 operating margin drop across rural community hospitals?", f_tfiles, "", "Operating margin fell by 14.2% across reconciled active facilities.", "", fresh_meta)
    p7 = _check_parallel_channels(fresh_card, fresh_note, "", "", "")
    cl7 = _check_closeout_scaffold(fresh_note, "Operating margin fell by 14.2%.", ["Executive Bridge", "Merger Linkage", "Case-Mix Decomposition", "Cost Reconciliation"])
    r7 = _check_rubric_balance(fresh_note, REPO)
    hon7 = _check_combo_honesty(fresh_card, fresh_note, "", "")
    g7_gen = _check_planted_model_race_generated(fresh_card, fresh_note, fresh_meta, "# packages verified public agency releases from cache\n")
    g7_con = _check_planted_model_race_contest(fresh_docs, fresh_note, "Operating margin fell by 14.2% across reconciled active facilities.")
    g7 = (not p7) and (not f_vec["cleaning_tells"]) and (not cl7) and (len(f_vec["gen2_tells"]) < 3) and (not f_vec["is_pure_synthetic"]) and (not hon7) and (not any(x[0] == "BLOCK" for x in r7)) and (not g7_gen) and (not g7_con)
    ok &= g7
    print("  %s  fresh 2026-12-17 real-public-data mixed-step design passes cleanly (gen2=%d/6, synth=%s, gen=%d, contest=%d)" % (
        "PASS" if g7 else "FAIL", len(f_vec["gen2_tells"]), f_vec["is_pure_synthetic"], len(g7_gen), len(g7_con)))

    print("SELFTEST %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return _selftest()
    enforce_all = "--enforce" in argv
    args = [a for a in argv if a != "--enforce"]
    if args and args[0] == "--all":
        bad = 0
        for p in sorted(CARDS_DIR.glob("*.json")):
            res = evaluate(p.stem, enforce_all=enforce_all)
            bad |= _print_result(res)
        return bad
    if not args:
        print(__doc__)
        return 2
    res = evaluate(args[0], enforce_all=enforce_all)
    return _print_result(res)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
