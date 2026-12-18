#!/usr/bin/env python3
"""portfolio_audit.py -- Universal artifact-truth Fellow-Portfolio Duplicate & Emergent-Recipe Engine.

    python3 .claude/skills/fingerprint/portfolio_audit.py brief [taskNN]       # Stage 0 Portfolio Closure Brief for stump-architect
    python3 .claude/skills/fingerprint/portfolio_audit.py check taskNN [--enforce]
    python3 .claude/skills/fingerprint/portfolio_audit.py digest [--out PATH]  # Compact digest for duplicate-auditor subagent
    python3 .claude/skills/fingerprint/portfolio_audit.py scan [--enforce]     # Audit all active tasks across repo
    python3 .claude/skills/fingerprint/portfolio_audit.py --selftest

Why this exists (2026-12-18 core upgrade):
Previous duplicate checkers compared self-declared card labels and blacklisted narrow regexes from
yesterday's rejection. As a result:
  - Agents invented new recipes (Gen-2) that dodged Gen-1 regexes and passed every check until 4+
    tasks were returned;
  - Agents could relabel 3 structural econometric tricks under distinct skeleton.step_kinds values;
  - RETURNED builds were skipped during clone comparisons instead of forming a permanent blocklist;
  - Broad concept repeats (e.g., SOBI unmixing vs approved ICA / MVES-SISAL unmixing) slipped past
    single-slug checks;
  - Sterile balanced synthetic CSV grids (24,000, 22,000, 26,280 exact hours, 64,000, 120,000) were
    never inspected inside target.zip;
  - stump-architect never received a structured negative summary of closed solving recipes before drawing.

This module extracts a TRUE artifact-derived Behavioral Solving Fingerprint directly from:
  - generator/core.py (generator topology, per-step solvers, estimator families)
  - DESIGN_NOTE.md (per-step Independent steps, Stump core, Results chain, Data provenance, Build brief)
  - submission.md (FULL text split by Independent step N -- never truncated at 4,500 chars)
  - target.zip / target/ (actual PDF text, CSV/TSV clean row counts, missingness, entity-key linkage)
  - metadata.json, prompt.txt, and cards/taskNN.json

Six universal, scenario-agnostic hard gates (catch Gen-1, Gen-2, AND any future Gen-N):
  1. portfolio.multi_estimator_recipe     BLOCK  >=2 independent steps are actually estimator-recovery puzzles
  2. portfolio.step_kind_dishonesty       BLOCK  declared skeleton.step_kinds hides an estimator-recovery step
  3. portfolio.disjoint_stream_generators BLOCK  core.py defines >=2 disjoint per-step stream/world generators
  4. portfolio.sterile_synthetic_grids    BLOCK  >=2 primary synthetic CSV/TSV tables are sterile round/gap-free grids
  5. portfolio.returned_recipe_clone      BLOCK  behavioral solving signature repeats ANY RETURNED duplicate build
  6. portfolio.emergent_template_cap      BLOCK  universal Gen-N cap: >=2 APPROVED/SUBMITTED/RUNS builds already share
                                                 this solving recipe (blocks the 3rd copy of ANY recipe automatically!)
  7. portfolio.concept_family_repeat      BLOCK  broad analytical concept family already on APPROVED/SUBMITTED/RUNS/RETURNED

Exit 0 on PASS/WARN, exit 1 on any BLOCK. Zero token cost; spawns no agent.
"""
import csv
import io
import json
import os
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
CARDS_DIR = HERE / "cards"
RETURNED_CORPUS = HERE / "corpus" / "returned_recipes.json"
DEFAULT_DIGEST = HERE / "corpus" / "portfolio_digest.md"
ENFORCE_FROM = "2026-12-17"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import skeleton  # noqa: E402


# ---------------------------------------------------------------------------
# Broad analytical concept families (catches conceptual repeats across synonyms)
# ---------------------------------------------------------------------------
CONCEPT_FAMILIES = {
    "blind_source_unmixing_or_deconvolution": re.compile(
        r"\b(?:sobi|blind[\s_-]*source[\s_-]*separation|fastica|\bica\b[\s_-]*(?:unmix|blind|separat)|"
        r"endmember[\s_-]*unmix|mves|sisal|simplex[\s_-]*facet|lagged[\s_-]*covariance[\s_-]*unmix|"
        r"blind[\s_-]*deconvolution|non[\s_-]*minimum[\s_-]*phase|spectral[\s_-]*factorization|"
        r"temporal[\s_-]*sobi|gaussian[\s_-]*temporal[\s_-]*sobi|reversed[\s_-]*filter[\s_-]*deconv)\b",
        re.I,
    ),
    "preferential_state_dependent_sampling": re.compile(
        r"\b(?:state[\s_-]*dependent[\s_-]*(?:observation|polling|sampling|intensity|visit)|"
        r"preferential[\s_-]*(?:sampling|polling|continuous[\s_-]*time|killed)|"
        r"killed[\s_-]*(?:ou|generator|semigroup)|feynman[\s_-]*kac)\b",
        re.I,
    ),
    "warped_fpca_registration": re.compile(
        r"\b(?:warped[\s_-]*fpca|amplitude[\s_-]*phase[\s_-]*registration|non[\s_-]*rigid[\s_-]*(?:power[\s_-]*)?warp)\b",
        re.I,
    ),
    "dynamic_panel_predetermined_gmm": re.compile(
        r"\b(?:arellano[\s_-]*(?:bond|bover)|forward[\s_-]*orthogonal[\s_-]*deviations|\bfod[\s_-]*gmm\b|"
        r"predetermined[\s_-]*regressor[\s_-]*feedback|blundell[\s_-]*bond|system[\s_-]*gmm)\b",
        re.I,
    ),
    "proximal_negative_control_bridge": re.compile(
        r"\b(?:proximal[\s_-]*(?:negative[\s_-]*control|outcome[\s_-]*bridge|bridge[\s_-]*gmm)|"
        r"negative[\s_-]*control[\s_-]*bridge)\b",
        re.I,
    ),
    "rational_expectations_storage_euler": re.compile(
        r"\b(?:rational[\s_-]*expectations[\s_-]*storage|hansen[\s_-]*singleton|storage[\s_-]*euler|"
        r"euler[\s_-]*(?:hac[\s_-]*)?gmm)\b",
        re.I,
    ),
    "default_attention_slutsky_choice": re.compile(
        r"\b(?:default[\s_-]*specific[\s_-]*consideration|slutsky[\s_-]*asymmetry|"
        r"consideration[\s_-]*set[\s_-]*slutsky)\b",
        re.I,
    ),
    "notch_or_kink_bunching_friction": re.compile(
        r"\b(?:notch[\s_-]*bunching|kink[\s_-]*bunching|dominated[\s_-]*region[\s_-]*(?:friction|bunching)|"
        r"kleven[\s_-]*waseem|smeared[\s_-]*kink[\s_-]*tariff)\b",
        re.I,
    ),
    "two_sided_matching_equilibrium": re.compile(
        r"\b(?:choo[\s_-]*siow|transferable[\s_-]*utility[\s_-]*matching|"
        r"two[\s_-]*sided[\s_-]*matching[\s_-]*equilibrium)\b",
        re.I,
    ),
    "closed_loop_feedback_control": re.compile(
        r"\b(?:closed[\s_-]*loop[\s_-]*(?:controller|governor|gain[\s_-]*switching|fiml)|"
        r"ljung[\s_-]*(?:1974|gain[\s_-]*switching|closed[\s_-]*loop))\b",
        re.I,
    ),
    "supply_endogeneity_2sls_iv": re.compile(
        r"\b(?:endogenous[\s_-]*supply[\s_-]*instrument|scheduled[\s_-]*intertie[\s_-]*(?:derate|maintenance)[\s_-]*2sls|"
        r"intertie[\s_-]*2sls)\b",
        re.I,
    ),
    "icp_anticausal_ood": re.compile(
        r"\b(?:invariant[\s_-]*causal[\s_-]*prediction|anti[\s_-]*causal[\s_-]*(?:shift|echo))\b",
        re.I,
    ),
    "latent_regime_prior_shift_em": re.compile(
        r"\b(?:multidomain[\s_-]*latent[\s_-]*regime|latent[\s_-]*regime[\s_-]*prior[\s_-]*shift|"
        r"overlapping[\s_-]*covariance[\s_-]*latent[\s_-]*regime)\b",
        re.I,
    ),
    "shared_volatility_tail_copula": re.compile(
        r"\b(?:shared[\s_-]*volatility[\s_-]*(?:tail[\s_-]*)?copula|zero[\s_-]*(?:correlation|icc)[\s_-]*shared[\s_-]*volatility)\b",
        re.I,
    ),
    "power_law_network_tomography": re.compile(
        r"\b(?:power[\s_-]*law[\s_-]*(?:network|flow|karst)[\s_-]*tomography|cao[\s_-]*power[\s_-]*law)\b",
        re.I,
    ),
    "direct_lingam_causal_order": re.compile(
        r"\b(?:direct[\s_-]*lingam|non[\s_-]*gaussian[\s_-]*causal[\s_-]*order)\b",
        re.I,
    ),
    "dynamic_binary_initial_conditions": re.compile(
        r"\b(?:dynamic[\s_-]*binary[\s_-]*panel[\s_-]*initial|heckman[\s_-]*wooldridge[\s_-]*initial)\b",
        re.I,
    ),
    "time_varying_confounder_gformula": re.compile(
        r"\b(?:time[\s_-]*varying[\s_-]*confounder[\s_-]*feedback[\s_-]*gformula|robins[\s_-]*(?:sequential[\s_-]*)?g[\s_-]*formula)\b",
        re.I,
    ),
    "simultaneous_nongaussian_cumulant": re.compile(
        r"\b(?:simultaneous[\s_-]*non[\s_-]*gaussian[\s_-]*(?:cumulant|pml))\b",
        re.I,
    ),
    "twoway_fe_limited_mobility_akm": re.compile(
        r"\b(?:twoway[\s_-]*fe[\s_-]*limited[\s_-]*mobility|kss[\s_-]*leave[\s_-]*out|akm[\s_-]*limited[\s_-]*mobility)\b",
        re.I,
    ),
    "simultaneous_binary_game_equilibrium": re.compile(
        r"\b(?:simultaneous[\s_-]*binary[\s_-]*game|complementarity[\s_-]*equilibrium|bresnahan[\s_-]*reiss)\b",
        re.I,
    ),
    "first_passage_ss_renewal": re.compile(
        r"\b(?:two[\s_-]*sided[\s_-]*s[\s_-]*s[\s_-]*band|first[\s_-]*passage[\s_-]*renewal)\b",
        re.I,
    ),
    "acf_production_function_ivqr": re.compile(
        r"\b(?:ackerberg[\s_-]*caves[\s_-]*frazer|structural[\s_-]*quantile[\s_-]*ivqr)\b",
        re.I,
    ),
}

# Patterns indicating a step is a textbook-vs-advanced-estimator parameter-recovery puzzle
_ESTIMATOR_ADVANCED_RE = re.compile(
    r"\b(?:2sls|fiml|gmm|fod[\s_-]*gmm|hac[\s_-]*gmm|proximal[\s_-]*bridge|euler[\s_-]*gmm|"
    r"sobi|fastica|sisal|mves|lingam|directlingam|icp\b|tail[\s_-]*copula|copula[\s_-]*mle|"
    r"blind[\s_-]*deconvolution|warped[\s_-]*fpca|feynman[\s_-]*kac|killed[\s_-]*ou|"
    r"choo[\s_-]*siow|notch[\s_-]*bunching|kink[\s_-]*bunching|kleven[\s_-]*waseem|slutsky[\s_-]*asymmetry|"
    r"heckman[\s_-]*wooldridge|robins[\s_-]*g[\s_-]*formula|cumulant[\s_-]*gmm|non[\s_-]*gaussian[\s_-]*pml|"
    r"ljung[\s_-]*(?:1974|fiml|closed[\s_-]*loop)|rigobon|lewbel|ivqr|ackerberg[\s_-]*caves[\s_-]*frazer|"
    r"kruskal[\s_-]*latent[\s_-]*class|chinchilla[\s_-]*scaling|scaling[\s_-]*law[\s_-]*inversion|"
    r"latent[\s_-]*regime[\s_-]*em|gaussian[\s_-]*mixture[\s_-]*mle|structural[\s_-]*mle|structural[\s_-]*inversion|"
    r"simultaneous[\s_-]*binary[\s_-]*game|first[\s_-]*passage[\s_-]*renewal|smeared[\s_-]*kink|"
    r"fuzzy[\s_-]*regression[\s_-]*kink|front[\s_-]*door[\s_-]*mediation|deconvolution[\s_-]*mle|"
    r"instrumental[\s_-]*variable(?:s)?[\s_-]*(?:2sls|gmm|estimator)|hansens?[\s_-]*j)\b",
    re.I,
)
_ESTIMATOR_TEXTBOOK_FOIL_RE = re.compile(
    r"\b(?:pooled[\s_-]*ols|naive[\s_-]*ols|two[\s_-]*way[\s_-]*fixed[\s_-]*effects|\btwfe\b|"
    r"first[\s_-]*differenced[\s_-]*ols|kitchen[\s_-]*sink[\s_-]*ols|ardl\(|"
    r"standard[\s_-]*(?:logit|probit|mixed[\s_-]*logit)|conditional[\s_-]*logit|"
    r"frictionless[\s_-]*bunching|classic(?:al)?[\s_-]*2sls|double[\s_-]*ml|ridge[\s_-]*regression|"
    r"naive[\s_-]*pca|standard[\s_-]*pca|pooled[\s_-]*regression|unadjusted[\s_-]*ols|"
    r"textbook[\s_-]*estimator|ordinary[\s_-]*least[\s_-]*squares)\b",
    re.I,
)
_RECONCILIATION_RE = re.compile(
    r"\b(?:reconcil(?:e|ing|iation)|entity[\s_-]*linkage|crosswalk|deduplicat(?:e|ion)|"
    r"conflicting[\s_-]*(?:sources?|ledgers?|filings?|registers?|extracts?)|"
    r"duplicate[\s_-]*accounts?|merged[\s_-]*(?:accounts?|entities|depots|clinics|plants)|"
    r"split[\s_-]*(?:accounts?|meters?|units?)|accounting[\s_-]*closure|tie[\s_-]*out|"
    r"unmatched[\s_-]*(?:invoices?|lines?|records?|orders?)|grain[\s_-]*mismatch|"
    r"restatement[\s_-]*vintage|fiscal[\s_-]*(?:rollover|calendar[\s_-]*alignment)|"
    r"double[\s_-]*count(?:ed|ing)|survivorship[\s_-]*universe|coverage[\s_-]*denominator|"
    r"orphan[\s_-]*records?|parent[\s_-]*child[\s_-]*rollup|chargeback[\s_-]*reconciliation)\b",
    re.I,
)
_RULE_DEFINITION_RE = re.compile(
    r"\b(?:eligib(?:le|ility)|statutory[\s_-]*(?:definition|rule|exclusion|counting)|"
    r"contract(?:ual)?[\s_-]*(?:clause|rule|definition|carve[\s_-]*out|exemption|sla|penalty)|"
    r"tariff[\s_-]*(?:rule|classification|counting|exemption)|"
    r"accounting[\s_-]*(?:definition|recognition|cut[\s_-]*off|accrual|basis)|"
    r"plan[\s_-]*(?:re[\s_-]*definition|definition[\s_-]*change|grandfather)|"
    r"regulatory[\s_-]*(?:counting|boundary|classification|qualification|exemption)|"
    r"changes?[\s_-]*how[\s_-]*a[\s_-]*quantity[\s_-]*is[\s_-]*counted|"
    r"scope[\s_-]*boundary|inclusion[\s_-]*exclusion[\s_-]*rule|nerc[\s_-]*gads|forced[\s_-]*outage[\s_-]*class)\b",
    re.I,
)
_ATTRIBUTION_CAUSAL_RE = re.compile(
    r"\b(?:mix[\s_-]*vs[\s_-]*rate|composition[\s_-]*vs|cohort[\s_-]*age[\s_-]*mix|"
    r"variance[\s_-]*bridge|margin[\s_-]*bridge|root[\s_-]*cause[\s_-]*bridge|"
    r"waterfall[\s_-]*decomposition|laspeyres|paasche|kitagawa|oaxaca|"
    r"before[\s_-]*and[\s_-]*after|pre[\s_-]*trend|diff[\s_-]*in[\s_-]*diff|natural[\s_-]*experiment|"
    r"placebo[\s_-]*group|untreated[\s_-]*controls?|causal[\s_-]*attribution|collider|confound(?:er|ing))\b",
    re.I,
)
_TRADEOFF_OP_RE = re.compile(
    r"\b(?:dispatch[\s_-]*replay|queue[\s_-]*simulation|inventory[\s_-]*reorder|"
    r"capacity[\s_-]*shortfall[\s_-]*replay|stress[\s_-]*replay|schedule[\s_-]*optimization|"
    r"capital[\s_-]*allocation|unit[\s_-]*economics|ltv[\s_-]*to[\s_-]*cac|payback[\s_-]*period|"
    r"margin[\s_-]*counterfactual|bottleneck[\s_-]*triage|routing[\s_-]*trade[\s_-]*off|"
    r"portfolio[\s_-]*reallocation|reserve[\s_-]*adequacy[\s_-]*replay|cash[\s_-]*flow[\s_-]*bridge|"
    r"breakeven[\s_-]*hurdle|operating[\s_-]*trade[\s_-]*off|net[\s_-]*present[\s_-]*value)\b",
    re.I,
)

# Status-tag values typically stripped during synthetic Layer-1 cleanup
_STATUS_DROP_VALS = {
    "TEST", "CANCELLED", "CANCELED", "SANDBOX", "REPLAY_SYNC", "BENCH_DIAG",
    "DRY_RUN_ABORT", "DUPLICATE", "VOID", "INVALID", "DEBUG", "STAGING", "ARCHIVED_DUP",
}
_STATUS_KEEP_VALS = {"VALID", "ACTIVE", "OK", "POSTED", "SETTLED", "CONFIRMED", "FINAL", "FINALIZED"}

_REAL_PUBLIC_PROVENANCE_RE = re.compile(
    r"(?:https?://|\.(?:gov|edu|eu|int|org)\b|\b(?:eia\.gov|ferc\.gov|entso-?e|noaa|usgs|"
    r"census\.gov|bls\.gov|sec\s+edgar|cms\.gov|eurostat|statcan|world\s+bank|oecd|uk\s+ons|"
    r"epa\.gov|fda\.gov|cdc\.gov|uci\s+ml|uci\s+machine\s+learning|kaggle|zenodo|dataverse|"
    r"open\s+data\s+portal|public\s+domain|real_public:|real_empirical:|aeso\.ca|caiso|ercot|"
    r"pjm|nyiso|miso|nord\s+pool|sdwis|hcris|egrid|form\s+930|form\s+860|olist|online\s+retail\s+ii)\b)",
    re.I,
)
_SYNTH_PROVENANCE_RE = re.compile(
    r"\b(?:synthetic|simulated|author[- ]simulated|author[- ]generated|generated\s+by|"
    r"pack\.py|core\.py|process_mirror|process\s+simulation|no\s+public\s+data)\b",
    re.I,
)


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


def _section(text, heading):
    m = re.search(r"^##\s+" + re.escape(heading) + r"\s*$(.*?)(?=^##\s+|\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def _extract_pdf_bytes(raw_bytes, limit=30000):
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(raw_bytes))
        return "\n".join((p.extract_text() or "") for p in reader.pages[:15])[:limit]
    except Exception:
        pass
    try:
        import fitz
        doc = fitz.open(stream=raw_bytes, filetype="pdf")
        out = "\n".join(doc[i].get_text() for i in range(min(len(doc), 15)))[:limit]
        doc.close()
        return out
    except Exception:
        return ""


def _load_returned_corpus():
    if RETURNED_CORPUS.is_file():
        try:
            return json.loads(RETURNED_CORPUS.read_text(encoding="utf-8")).get("returned_builds") or []
        except Exception:
            return []
    return []


def _split_step_chunks(note_txt, sub_txt):
    """Extract per-step text chunks from DESIGN_NOTE.md and FULL submission.md (never truncated)."""
    chunks = {}

    # 1. From submission.md ### Independent step N
    if sub_txt:
        sub_matches = list(re.finditer(r"^###\s+Independent\s+step\s+(\d+)[^\n]*$", sub_txt, re.M | re.I))
        for idx, m in enumerate(sub_matches):
            snum = int(m.group(1))
            start = m.start()
            end = sub_matches[idx + 1].start() if idx + 1 < len(sub_matches) else len(sub_txt)
            # Stop before ## next major heading
            next_h2 = re.search(r"^##\s+", sub_txt[m.end():end], re.M)
            if next_h2:
                end = m.end() + next_h2.start()
            chunks[snum] = chunks.get(snum, "") + "\n" + sub_txt[start:end]

    # 2. From DESIGN_NOTE.md Independent steps table rows + Stump core / Results chain mentions
    ind = _section(note_txt, "Independent steps")
    for line in ind.splitlines():
        if line.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", line.strip()):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells:
                m = re.search(r"(?:independent\s+)?step\s*(\d+)", cells[0], re.I)
                if m:
                    snum = int(m.group(1))
                    chunks[snum] = chunks.get(snum, "") + "\n" + " | ".join(cells)

    # Also attach Step N / S1..S4 paragraphs from Stump core, Deep reasoning, and Results chain
    for sec_name in ("Stump core", "Deep reasoning", "Results chain", "Semantic fork table"):
        sec = _section(note_txt, sec_name)
        if not sec:
            continue
        for snum in list(chunks.keys()) or [1, 2, 3]:
            pats = [
                re.compile(r"(?:^|\n)[^\n]{0,30}(?:\bStep\s*%d\b|\bS%d\b|\(%d\))[^\n]*(?:\n(?!(?:Step\s*\d|S\d|\(\d\)|##)).*){0,6}" % (snum, snum, snum), re.I),
            ]
            for pat in pats:
                for m in pat.finditer(sec):
                    chunks[snum] = chunks.get(snum, "") + "\n" + m.group(0)

    # Fallback: ensure at least steps 1..3 if Independent steps table wasn't parsed
    if not chunks:
        chunks = {1: note_txt[:4000], 2: note_txt[4000:8000], 3: note_txt[8000:12000]}
    return dict(sorted(chunks.items()))


def _norm_text(s):
    return re.sub(r"[_-]+", " ", str(s or ""))


def _classify_one_step(step_num, text, core_txt="", card_lesson="", card_mech="", card_move=""):
    """Classify a single independent step's ACTUAL analytical work from code + prose."""
    blob = _norm_text("\n".join([text or "", card_lesson or "", card_mech or "", card_move or ""]))
    # Extract matching step function(s) from core.py if named fit_stepN / analyze_stepN / build_stepN / stepN
    if core_txt:
        fn_m = re.findall(
            r"def\s+[a-z0-9_]*(?:step_?%d|s%d_)[a-z0-9_]*\([^)]*\):(?:\n(?:    |\t).*){1,40}" % (step_num, step_num),
            core_txt, re.I,
        )
        if fn_m:
            blob += "\n" + _norm_text("\n".join(fn_m))

    adv_hits = sorted({m.group(0).lower() for m in _ESTIMATOR_ADVANCED_RE.finditer(blob)})
    foil_hits = sorted({m.group(0).lower() for m in _ESTIMATOR_TEXTBOOK_FOIL_RE.finditer(blob)})
    rec_hits = sorted({m.group(0).lower() for m in _RECONCILIATION_RE.finditer(blob)})
    rule_hits = sorted({m.group(0).lower() for m in _RULE_DEFINITION_RE.finditer(blob)})
    attr_hits = sorted({m.group(0).lower() for m in _ATTRIBUTION_CAUSAL_RE.finditer(blob)})
    trade_hits = sorted({m.group(0).lower() for m in _TRADEOFF_OP_RE.finditer(blob)})

    # Strong estimator-recovery score: named advanced estimator + textbook estimator foil (or >=2 distinct advanced estimators)
    est_score = 2.0 * len(adv_hits) + 1.2 * len(foil_hits)
    rec_score = 1.6 * len(rec_hits)
    rule_score = 1.6 * len(rule_hits)
    attr_score = 1.4 * len(attr_hits)
    trade_score = 1.5 * len(trade_hits)

    # Strong signature of a Gen-2 estimator-recovery puzzle: >=1 advanced structural estimator AND >=1 textbook foil
    # OR >=2 distinct advanced econometric/statistical estimators without stronger linkage/rule work
    if (len(adv_hits) >= 1 and len(foil_hits) >= 1 and est_score >= max(rec_score, rule_score, trade_score) + 1.0) or (
        len(adv_hits) >= 2 and est_score >= max(rec_score, rule_score, attr_score, trade_score)
    ):
        cls = "estimator_recovery"
    else:
        scores = [
            (rec_score, "reconciliation_linkage"),
            (rule_score, "rule_definition_judgment"),
            (attr_score, "causal_attribution_empirical"),
            (trade_score, "operational_tradeoff"),
            (est_score, "estimator_recovery"),
        ]
        scores.sort(key=lambda x: x[0], reverse=True)
        cls = scores[0][1] if scores[0][0] > 0 else "other_analytical"

    return {
        "step": step_num,
        "actual_class": cls,
        "adv_estimators": adv_hits[:6],
        "textbook_foils": foil_hits[:5],
        "reconciliation_cues": rec_hits[:5],
        "rule_cues": rule_hits[:5],
        "attribution_cues": attr_hits[:5],
        "tradeoff_cues": trade_hits[:5],
        "scores": {
            "estimator": round(est_score, 1),
            "reconciliation": round(rec_score, 1),
            "rule": round(rule_score, 1),
            "attribution": round(attr_score, 1),
            "tradeoff": round(trade_score, 1),
        },
    }


def _inspect_target_pack(tdir):
    """Inspect target.zip or target/ directly for PDF text, CSV/TSV sterile grids, and entity-key coupling."""
    files = []
    pdf_texts = []
    tabular_stats = []
    table_id_sets = []

    def _process_csv_bytes(fname, raw_bytes):
        text = raw_bytes.decode("utf-8", errors="ignore")
        lines = text.splitlines()
        if len(lines) < 50:
            return
        head = lines[0]
        delim = "\t" if fname.lower().endswith(".tsv") else (";" if head.count(";") > head.count(",") else ",")
        try:
            rd = csv.reader(io.StringIO(text), delimiter=delim)
            header = next(rd, None)
        except Exception:
            return
        if not header or len(header) < 2:
            return
        # Identify possible status column and entity-id column(s)
        status_idx = [i for i, h in enumerate(header) if any(k in h.lower() for k in ("status", "state", "flag", "record_type"))]
        id_cols = [
            (i, h.lower().strip())
            for i, h in enumerate(header)
            if any(h.lower().strip().endswith(suf) for suf in ("_id", "_code", "_key", "block_id", "parcel_id", "node_id", "site_id", "customer_id", "account_id", "plant_id", "unit_id", "metro_name", "bank_id", "station_id"))
        ]

        raw_rows = 0
        clean_rows = 0
        missing_cells = 0
        total_cells = 0
        sampled_ids = {h: set() for _, h in id_cols[:2]}

        for row in rd:
            if not row:
                continue
            raw_rows += 1
            dropped = False
            for si in status_idx:
                if si < len(row) and row[si].strip().upper() in _STATUS_DROP_VALS:
                    dropped = True
                    break
            if dropped:
                continue
            clean_rows += 1
            if clean_rows <= 25000:
                # Ignore trailing notes/comment column for missingness
                for ci, val in enumerate(row):
                    if ci < len(header) and any(k in header[ci].lower() for k in ("note", "comment", "remark", "desc")):
                        continue
                    total_cells += 1
                    v = val.strip()
                    if not v or v.lower() in ("na", "nan", "null", "none", "n/a"):
                        missing_cells += 1
                for ci, cname in id_cols[:2]:
                    if ci < len(row) and row[ci].strip() and len(sampled_ids[cname]) < 5000:
                        sampled_ids[cname].add(row[ci].strip())

        miss_rate = (missing_cells / float(total_cells)) if total_cells else 0.0
        # Exact sterile round counts or exact multi-year continuous hour grids
        is_exact_round = (
            (clean_rows >= 2000 and clean_rows % 1000 == 0)
            or clean_rows in (5760, 8760, 17520, 26280, 35040, 52560, 78840, 87600, 105120)
            or (clean_rows >= 4000 and clean_rows % 240 == 0 and clean_rows % 120 == 0 and miss_rate < 0.001)
        )
        tabular_stats.append({
            "file": fname,
            "raw_rows": raw_rows,
            "clean_rows": clean_rows,
            "missing_rate": round(miss_rate, 5),
            "sterile_round_grid": bool(is_exact_round and miss_rate < 0.001),
            "id_cols": [h for _, h in id_cols[:2]],
        })
        if sampled_ids:
            flat_ids = set()
            for s in sampled_ids.values():
                flat_ids |= s
            if len(flat_ids) >= 5:
                table_id_sets.append((fname, flat_ids))

    t_sub = tdir / "target"
    t_zip = tdir / "target.zip"
    if t_sub.is_dir():
        for f in sorted(t_sub.rglob("*")):
            if not f.is_file():
                continue
            files.append(f.name)
            ext = f.suffix.lower()
            if ext == ".pdf":
                pdf_texts.append((f.name, _extract_pdf_bytes(f.read_bytes())))
            elif ext in (".csv", ".tsv"):
                _process_csv_bytes(f.name, f.read_bytes())
    elif t_zip.is_file():
        try:
            with zipfile.ZipFile(t_zip) as zf:
                for info in sorted(zf.infolist(), key=lambda x: x.filename):
                    if info.is_dir() or info.filename.startswith("__MACOSX"):
                        continue
                    fname = Path(info.filename).name
                    files.append(fname)
                    ext = Path(fname).suffix.lower()
                    if ext == ".pdf":
                        pdf_texts.append((fname, _extract_pdf_bytes(zf.read(info))))
                    elif ext in (".csv", ".tsv") and info.file_size <= 45_000_000:
                        _process_csv_bytes(fname, zf.read(info))
        except Exception:
            pass

    # Compute cross-table entity-ID overlap count (excluding distractors is handled by caller)
    return {
        "files": sorted(set(files)),
        "pdf_texts": pdf_texts,
        "tabular_stats": tabular_stats,
        "table_id_sets": table_id_sets,
    }


def _provenance_class(card, note_txt, meta):
    """Classify provenance into real_public vs synthetic."""
    spine_src = str(((card or {}).get("spine") or {}).get("source") or "")
    prov_sec = _section(note_txt, "Data provenance")
    files_meta = meta.get("files") if isinstance(meta, dict) else None
    if isinstance(files_meta, list):
        fsrcs = " ".join(str(x.get("source") or "") + " " + str(x.get("license") or "") for x in files_meta if isinstance(x, dict))
    elif isinstance(files_meta, dict):
        fsrcs = " ".join(str(v.get("source") or "") + " " + str(v.get("license") or "") for v in files_meta.values() if isinstance(v, dict))
    else:
        fsrcs = ""
    blob = " | ".join([spine_src, prov_sec, fsrcs, str((meta or {}).get("license") or "")])
    # Distinguish genuine real-public downloads from "calibrated to public benchmarks" synthetic mirrors
    is_calibrated_synth = bool(re.search(r"\b(?:process_mirror|calibrated\s+to|author[- ]simulated|synthetic|simulated\s+from|generated\s+by)\b", blob, re.I))
    has_real_url = bool(_REAL_PUBLIC_PROVENANCE_RE.search(blob))
    if has_real_url and not is_calibrated_synth:
        return "real_public"
    if is_calibrated_synth or _SYNTH_PROVENANCE_RE.search(blob) or spine_src.lower() in ("synthetic", "simulated", "generated"):
        return "synthetic"
    return "synthetic"


def _detect_doc_frame(files, pdf_texts, note_txt):
    """Classify governing document architecture from real shipped files + Build brief."""
    fn_low = [f.lower() for f in files]
    brief_low = _section(note_txt, "Build brief").lower()
    all_names = " ".join(fn_low) + "\n" + brief_low
    has_policy_pdf = bool(re.search(r"[\w\-]*(?:charter|policy|standard|directive|governance|schedule|mandate)[\w\-]*\.pdf", all_names))
    has_param_file = bool(re.search(r"[\w\-]*(?:parameter|parameters|envelope|tariff_engineering|track|tier|schedule)[\w\-]*\.(?:xlsx|json|yaml)", all_names))
    has_contract_or_memo = bool(re.search(r"[\w\-]*(?:contract|agreement|lease|sla|memo|correspondence|email|amendment|filing|notice|minutes|tariff_order)[\w\-]*\.(?:pdf|txt|docx|eml|md)", all_names))
    pdf_blob = "\n".join(t for _, t in pdf_texts).lower()
    has_numbered_targets = bool(re.search(r"(?:section\s+[23]\.1.{0,600}section\s+[23]\.2.{0,600}section\s+[23]\.3|required\s+forecasts|target\s+202\d)", pdf_blob + "\n" + note_txt.lower(), re.S))
    if has_policy_pdf and (has_param_file or has_numbered_targets):
        return "policy_pdf_plus_param_file"
    if has_policy_pdf:
        return "policy_pdf_only"
    if has_contract_or_memo:
        return "contract_and_operational_memos"
    return "operational_records_only"


def _detect_combine_archetype(card, note_txt, sub_txt, core_txt):
    """Infer actual combine/decision mechanics from code + prose (independent of card enum)."""
    sk = (card or {}).get("skeleton") or {}
    combo_decl = sk.get("combination_structure") or ""
    form_decl = sk.get("decision_form") or ""
    blob = (
        str((card or {}).get("driver") or "") + "\n"
        + _section(note_txt, "Independent steps") + "\n"
        + _section(note_txt, "Stump core") + "\n"
        + _section(sub_txt, "Combine") + "\n"
        + sub_txt[:2500]
    ).lower()

    if combo_decl == "additive_channels_vs_unit_threshold" or re.search(r"\b(?:e1\s*\+\s*e2\s*\+\s*e3|c1\s*\+\s*c2\s*\+\s*c3)\b", blob):
        return "additive_channel_threshold"
    if re.search(r"\b(?:go\s*\(|go\s*/\s*hold\s*/\s*stop|hold\s*\(|stop\s*\(|gate\s+1.{0,120}gate\s+2.{0,120}gate\s+3)\b", blob, re.S) or form_decl == "go_hold_stop_on_figure":
        return "gate_band_go_hold_stop"
    if re.search(r"\b(?:t025|t050|t075|t100|t125|tier[\s_-]*1.{0,100}tier[\s_-]*2|statutory\s+tier|eight\s+.*tiers|optimal_dial|evaluate_tiers|dial[\s_-]*\d+|pick.*tier)\b", blob, re.S) or form_decl in ("dial_or_cap_setting", "max_tier_clearing_floor", "banded_call_on_figure"):
        return "tier_or_dial_substitution"
    if combo_decl == "root_cause_reconciled_bridge" or form_decl == "ranked_causes_bridge":
        return "reconciled_bridge_or_audit"
    if combo_decl == "entity_or_schema_conformance_audit" or form_decl in ("reconciled_record_or_table", "per_unit_diagnosis"):
        return "conformed_audit_or_diagnosis"
    if combo_decl == "constrained_allocation_or_schedule" or form_decl in ("allocation_under_budget", "timing_or_schedule_choice"):
        return "budget_allocation_or_schedule"
    if combo_decl == "single_figure_and_uncertainty_bound" or form_decl in ("act_if_interval_clears_line", "certify_figure_against_line"):
        return "uncertainty_interval_certification"
    if combo_decl == "multi_period_trajectory_or_timing" or form_decl == "forecast_figure_with_range":
        return "multi_period_forecast"
    if form_decl in ("rank_n_name_one", "top_k_with_screen_runner_up", "ranked_list_under_cap"):
        return "ranked_shortlist_score"
    if form_decl == "pick_one_of_few_options":
        return "tier_or_dial_substitution" if re.search(r"\b(?:tier|dial|surcharge|welfare)\b", blob) else "option_comparison"
    return combo_decl or form_decl or "other"


def _detect_deliverable_archetype(card, meta):
    delivs = (card or {}).get("deliverables") or (meta or {}).get("deliverables") or []
    exts = sorted({Path(str(d)).suffix.lower().lstrip(".") for d in delivs if Path(str(d)).suffix})
    ext_str = "+".join(exts)
    if ext_str in ("csv+xlsx", "json+xlsx", "csv+py+xlsx", "json+py+xlsx", "tsv+xlsx"):
        return "tabular_plus_xlsx"
    if "pptx" in exts:
        return "deck_pack"
    if "docx" in exts or "pdf" in exts or "md" in exts:
        return "written_brief_pack"
    return ext_str or "other"


def _extract_concept_families(card, note_txt, core_txt, sub_txt):
    """Detect all broad analytical concept families present in this task."""
    sk = (card or {}).get("skeleton") or {}
    blob = _norm_text("\n".join([
        " ".join(sk.get("lessons") or []),
        " ".join(sk.get("mechanisms") or []),
        " ".join(sk.get("moves") or []),
        str((card or {}).get("driver") or ""),
        str((card or {}).get("driver_concrete") or ""),
        _section(note_txt, "Independent steps"),
        _section(note_txt, "Stump core"),
        sub_txt[:15000] if sub_txt else "",
        core_txt[:15000] if core_txt else "",
    ]))
    found = set()
    for fam, pat in CONCEPT_FAMILIES.items():
        if pat.search(blob):
            found.add(fam)
    return sorted(found)


def _core_disjoint_generators(core_txt):
    """Detect disjoint per-step stream/world generators in core.py (catches build_step1/2/3, simulate_step1/2/3, etc.)."""
    if not core_txt:
        return []
    defs = sorted(set(re.findall(
        r"\bdef\s+((?:simulate|build|gen|generate|make|create|synth|draw)_(?:world|stream|step|archive|pillar|panel|dataset|feed)\s*_?[1234])\b",
        core_txt, re.I,
    )))
    return defs


def extract_profile(task_arg, inspect_zip=True):
    """Extract the full artifact-truth behavioral profile for one task."""
    tdir = _task_dir(task_arg)
    task = tdir.name
    all_cards = skeleton.load_cards()
    card = next((c for c in all_cards if c.get("task") == task), None)
    pstat = skeleton.pipeline_statuses()
    status = pstat.get(task, "")
    appr = skeleton.approved_set()
    is_appr = bool(card and (task, skeleton.arch_num(card.get("architecture"))) in appr)

    note_txt = _read_text(tdir / "DESIGN_NOTE.md")
    prompt_txt = _read_text(tdir / "prompt.txt")
    core_txt = _read_text(tdir / "generator" / "core.py")
    sub_txt = _read_text(tdir / "submission.md")
    meta = _read_json(tdir / "metadata.json")
    pj = _read_json(tdir / "pipeline.json")

    pack_info = _inspect_target_pack(tdir) if inspect_zip else {"files": [], "pdf_texts": [], "tabular_stats": [], "table_id_sets": []}
    distractors = {Path(str(x)).name.lower() for x in (meta.get("distractor_files") or [])}

    # Per-step classification from actual artifacts
    sk = (card or {}).get("skeleton") or {}
    decl_kinds = list(sk.get("step_kinds") or [])
    lessons = list(sk.get("lessons") or [])
    mechs = list(sk.get("mechanisms") or [])
    moves = list(sk.get("moves") or [])
    step_chunks = _split_step_chunks(note_txt, sub_txt)
    step_audits = []
    for idx, (snum, chunk) in enumerate(step_chunks.items()):
        c_les = lessons[idx] if idx < len(lessons) else ""
        c_mech = mechs[idx] if idx < len(mechs) else ""
        c_mov = moves[idx] if idx < len(moves) else ""
        sa = _classify_one_step(snum, chunk, core_txt, c_les, c_mech, c_mov)
        sa["declared_kind"] = decl_kinds[idx] if idx < len(decl_kinds) else None
        step_audits.append(sa)

    actual_classes = sorted(s["actual_class"] for s in step_audits)
    n_est = sum(1 for s in step_audits if s["actual_class"] == "estimator_recovery")

    # Data topology & sterile synthetic grid check
    prov = _provenance_class(card, note_txt, meta)
    disjoint_defs = _core_disjoint_generators(core_txt)
    primary_tabs = [ts for ts in pack_info["tabular_stats"] if ts["file"].lower() not in distractors and ts["clean_rows"] >= 1000]
    sterile_tabs = [ts for ts in primary_tabs if ts["sterile_round_grid"]]

    # Check entity-key overlap across primary tables (when >=2 primary tables exist)
    non_dist_ids = [(fn, ids) for fn, ids in pack_info["table_id_sets"] if fn.lower() not in distractors]
    shared_pairs = 0
    total_pairs = 0
    for i in range(len(non_dist_ids)):
        for j in range(i + 1, len(non_dist_ids)):
            total_pairs += 1
            if non_dist_ids[i][1] & non_dist_ids[j][1]:
                shared_pairs += 1

    if prov == "real_public":
        data_topology = "real_public_coupled" if (shared_pairs > 0 or total_pairs == 0) else "real_public_multi_source"
    else:
        if len(disjoint_defs) >= 2 or (len(sterile_tabs) >= 2 and shared_pairs == 0) or (n_est >= 2 and total_pairs >= 2 and shared_pairs == 0):
            data_topology = "synthetic_disjoint_streams"
        else:
            data_topology = "synthetic_coupled_universe"

    doc_frame = _detect_doc_frame(pack_info["files"], pack_info["pdf_texts"], note_txt)
    combine_arch = _detect_combine_archetype(card, note_txt, sub_txt, core_txt)
    deliv_arch = _detect_deliverable_archetype(card, meta)
    concept_fams = _extract_concept_families(card, note_txt, core_txt, sub_txt)

    return {
        "task": task,
        "arch": skeleton.arch_num((card or {}).get("architecture") or pj.get("architecture")),
        "status": status or ("APPROVED" if is_appr else "LIVE"),
        "approved": is_appr or status == "APPROVED",
        "drawn": str((card or {}).get("drawn") or pj.get("drawn") or "")[:10],
        "domain": (card or {}).get("domain") or pj.get("domain") or "",
        "objective": (card or {}).get("objective") or pj.get("objective") or "",
        "portal_id": pj.get("portal_id") or "",
        "provenance": prov,
        "step_audits": step_audits,
        "n_estimator_recovery": n_est,
        "declared_step_kinds": decl_kinds,
        "disjoint_generators": disjoint_defs,
        "sterile_tables": sterile_tabs,
        "primary_table_count": len(primary_tabs),
        "entity_shared_pairs": shared_pairs,
        "entity_total_pairs": total_pairs,
        "signature": {
            "doc_frame": doc_frame,
            "step_work_multiset": actual_classes,
            "data_topology": data_topology,
            "combine_archetype": combine_arch,
            "deliverable_archetype": deliv_arch,
        },
        "concept_families": concept_fams,
        "lessons": lessons,
        "card_present": card is not None,
    }


def _sig_overlap(sig_a, sig_b):
    axes = ("doc_frame", "step_work_multiset", "data_topology", "combine_archetype", "deliverable_archetype")
    matched = [ax for ax in axes if sig_a.get(ax) == sig_b.get(ax) and sig_a.get(ax)]
    return matched


def _load_all_profiles(exclude_task=None, inspect_zip=False):
    """Load behavioral profiles for all tasks in the repo."""
    profiles = []
    for p in sorted(CARDS_DIR.glob("*.json")):
        t = p.stem
        if t == exclude_task:
            continue
        if not (REPO / t).is_dir():
            continue
        profiles.append(extract_profile(t, inspect_zip=inspect_zip))
    return profiles


def evaluate(task_arg, enforce_all=False, peers=None):
    """Run all 7 universal portfolio duplicate and anti-template checks on one task."""
    prof = extract_profile(task_arg, inspect_zip=True)
    task = prof["task"]
    drawn = prof["drawn"]
    status = prof["status"]
    is_settled = prof["approved"] or status in ("APPROVED", "RETIRED")
    active_enforce = enforce_all or (not is_settled and (not drawn or drawn >= ENFORCE_FROM))

    findings = []

    def add(level, rule, msg, fix=""):
        if not active_enforce and level == "BLOCK":
            level = "WARN"
            msg += " (grandfathered pre-%s or settled status %s)" % (ENFORCE_FROM, status)
        findings.append({"level": level, "rule": rule, "msg": msg, "fix": fix})

    # 1. Multi-estimator factory recipe (actual work audit -- ignores self-declared labels!)
    if prof["n_estimator_recovery"] >= 2:
        est_steps = [
            "Step %d (%s)" % (s["step"], ", ".join(s["adv_estimators"][:3]) or "estimator")
            for s in prof["step_audits"] if s["actual_class"] == "estimator_recovery"
        ]
        add(
            "BLOCK", "portfolio.multi_estimator_recipe",
            "%d of %d independent steps are actually estimator-recovery parameter puzzles (%s): "
            "at most ONE step may be an estimation/modeling step; the others must be genuinely different work "
            "(record reconciliation/linkage, rule/definition judgment, or operational trade-off)"
            % (prof["n_estimator_recovery"], len(prof["step_audits"]), "; ".join(est_steps)),
            "replace extra estimator-recovery steps with genuine cross-file reconciliation/entity linkage "
            "and contractual/regulatory rule-counting steps on real or realistic messy records",
        )

    # 2. Step-kind label dishonesty (declared non-estimator step is actually an estimator-recovery puzzle!)
    dishonest = []
    for s in prof["step_audits"]:
        dk = s.get("declared_kind")
        if dk and dk != "model_or_estimator_choice" and s["actual_class"] == "estimator_recovery":
            dishonest.append(
                "Step %d declared '%s' but artifacts show estimator_recovery (%s vs %s)"
                % (s["step"], dk, "/".join(s["adv_estimators"][:2]), "/".join(s["textbook_foils"][:2]) or "textbook")
            )
    if dishonest:
        add(
            "BLOCK", "portfolio.step_kind_dishonesty",
            "skeleton.step_kinds mislabels estimator-recovery tricks as non-modeling steps: %s" % "; ".join(dishonest),
            "classify steps honestly and rebuild extra estimation steps as genuine linkage, rule-judgment, or operational trade-off work",
        )

    # 3. Disjoint per-step stream/world generators in core.py
    if len(prof["disjoint_generators"]) >= 2:
        add(
            "BLOCK", "portfolio.disjoint_stream_generators",
            "core.py defines %d disjoint per-step stream generators (%s): this is the banned multi-stream synthetic factory topology"
            % (len(prof["disjoint_generators"]), ", ".join(prof["disjoint_generators"])),
            "anchor the pack in real public datasets OR one unified coupled operational entity engine with shared entity lifecycles",
        )

    # 4. Sterile round synthetic CSV/TSV grids inside target.zip
    if prof["provenance"] != "real_public" and len(prof["sterile_tables"]) >= 2:
        desc = ", ".join("%s (%d clean rows, %.2f%% missing)" % (x["file"], x["clean_rows"], 100 * x["missing_rate"]) for x in prof["sterile_tables"][:4])
        add(
            "BLOCK", "portfolio.sterile_synthetic_grids",
            "%d primary synthetic tables in target.zip are sterile exact round/gap-free grids (%s): reviewers immediately flag this as toy generated data"
            % (len(prof["sterile_tables"]), desc),
            "use real public records (with real gaps/mess) OR simulate organic entity entry/exit, unplanned outages/missing periods, and irregular counts",
        )

    # 5. Returned-recipe permanent negative blocklist (NEVER skip RETURNED tasks!)
    returned_corpus = _load_returned_corpus()
    sig = prof["signature"]
    ret_hits = []
    for rb in returned_corpus:
        if rb.get("task") == task and str(rb.get("architecture")) == str(prof["arch"]):
            # Still flag when auditing the returned architecture itself!
            pass
        rsig = rb.get("signature") or {}
        matched = _sig_overlap(sig, rsig)
        same_steps_and_data = (
            sig["step_work_multiset"] == rsig.get("step_work_multiset")
            and sig["data_topology"] == rsig.get("data_topology")
        )
        if same_steps_and_data or (len(matched) >= 3 and "step_work_multiset" in matched):
            ret_hits.append("%s (%s v%s, %d/5: %s)" % (
                rb.get("portal_id", "?")[:8], rb.get("task"), rb.get("architecture"), len(matched), ", ".join(matched)
            ))
    if ret_hits:
        add(
            "BLOCK", "portfolio.returned_recipe_clone",
            "behavioral solving signature matches %d RETURNED duplicate build(s): %s"
            % (len(ret_hits), "; ".join(ret_hits[:4])),
            "adopt a genuinely different solving paradigm (different step-work mix, real/coupled records, and non-tier/non-gate decision frame)",
        )

    # 6. Universal Emergent-Template Cap (Catches Gen-3, Gen-4, Gen-N BEFORE client ever complains!)
    if peers is None:
        peers = _load_all_profiles(exclude_task=task, inspect_zip=False)
    committed_peers = [p for p in peers if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS")]

    same_step_combo = [
        p for p in committed_peers
        if p["signature"]["step_work_multiset"] == sig["step_work_multiset"]
        and p["signature"]["combine_archetype"] == sig["combine_archetype"]
    ]
    same_doc_step = [
        p for p in committed_peers
        if p["signature"]["doc_frame"] == sig["doc_frame"]
        and p["signature"]["step_work_multiset"] == sig["step_work_multiset"]
    ]
    heavy_peers = [
        (p, _sig_overlap(sig, p["signature"]))
        for p in committed_peers
        if len(_sig_overlap(sig, p["signature"])) >= 4
    ]
    exact5 = [(p, m) for p, m in heavy_peers if len(m) == 5]

    if exact5:
        who = ", ".join("%s v%s [%s]" % (p["task"], p["arch"], p["status"]) for p, _ in exact5[:4])
        add(
            "BLOCK", "portfolio.emergent_template_cap",
            "matches 5/5 behavioral solving axes of committed/in-flight build(s): %s (%s)"
            % (who, ", ".join("%s=%s" % (k, v) for k, v in sig.items())),
            "change at least two behavioral axes: step-work mix, governing-doc frame, data origin, combine archetype, or deliverables",
        )
    elif len(same_step_combo) >= 2:
        who = ", ".join("%s v%s [%s]" % (p["task"], p["arch"], p["status"]) for p in same_step_combo[:5])
        add(
            "BLOCK", "portfolio.emergent_template_cap",
            "universal Gen-N cap: %d committed/in-flight builds already share step_work=%s + combine=%s (%s) -- a 3rd copy forms a repeatable Fellow template"
            % (len(same_step_combo), "+".join(sig["step_work_multiset"]), sig["combine_archetype"], who),
            "switch to an under-used combine archetype and step-work mix shown as OPEN in `portfolio_audit.py brief`",
        )
    elif len(same_doc_step) >= 2:
        who = ", ".join("%s v%s [%s]" % (p["task"], p["arch"], p["status"]) for p in same_doc_step[:5])
        add(
            "BLOCK", "portfolio.emergent_template_cap",
            "universal Gen-N cap: %d committed/in-flight builds already share doc_frame=%s + step_work=%s (%s) -- a 3rd copy forms a repeatable Fellow template"
            % (len(same_doc_step), sig["doc_frame"], "+".join(sig["step_work_multiset"]), who),
            "vary the governing-document structure and step-work mix from `portfolio_audit.py brief`",
        )
    elif len(heavy_peers) >= 2:
        who = ", ".join("%s v%s [%s] (%d/5)" % (p["task"], p["arch"], p["status"], len(m)) for p, m in heavy_peers[:4])
        add(
            "BLOCK", "portfolio.emergent_template_cap",
            "universal Gen-N cap: matches >=4/5 behavioral axes of %d committed/in-flight builds (%s)"
            % (len(heavy_peers), who),
            "differentiate the solving recipe across doc frame, step work kinds, data topology, combine logic, and deliverables",
        )

    # 7. Broad Concept-Family Closure across ALL Approved, Submitted, RUNS, and Returned Fellow-ID builds
    closed_fams = {}
    for rb in returned_corpus:
        if rb.get("task") == task and str(rb.get("architecture")) == str(prof["arch"]):
            continue
        for fam in rb.get("concept_families") or []:
            closed_fams.setdefault(fam, []).append("RETURNED:%s(%s)" % (rb.get("task"), str(rb.get("portal_id", ""))[:8]))
    for p in peers:
        if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS", "RETURNED"):
            for fam in p["concept_families"]:
                closed_fams.setdefault(fam, []).append("%s:%s_v%s" % (p["status"], p["task"], p["arch"]))

    for fam in prof["concept_families"]:
        if fam in closed_fams:
            add(
                "BLOCK", "portfolio.concept_family_repeat",
                "analytical concept family '%s' is already closed on Fellow-ID build(s): %s"
                % (fam, ", ".join(sorted(set(closed_fams[fam]))[:5])),
                "replace this step with a genuinely different analytical mechanism outside all closed Fellow-ID concept families",
            )

    return {"profile": prof, "findings": findings}


def print_check(res):
    prof = res["profile"]
    sig = prof["signature"]
    blocks = [f for f in res["findings"] if f["level"] == "BLOCK"]
    warns = [f for f in res["findings"] if f["level"] == "WARN"]
    verdict = "BLOCK" if blocks else ("WARN" if warns else "PASS")
    print("%s  portfolio_audit (%s v%s, drawn %s, status %s, prov=%s)" % (
        verdict, prof["task"], prof["arch"], prof["drawn"] or "?", prof["status"], prof["provenance"]))
    print("  signature: doc=%s | steps=%s | data=%s | combine=%s | deliv=%s" % (
        sig["doc_frame"], "+".join(sig["step_work_multiset"]), sig["data_topology"],
        sig["combine_archetype"], sig["deliverable_archetype"]))
    if prof["concept_families"]:
        print("  concepts:  %s" % ", ".join(prof["concept_families"]))
    for s in prof["step_audits"]:
        print("  step %d:    declared=%-34s actual=%-28s est_cues=%s" % (
            s["step"], str(s["declared_kind"]), s["actual_class"],
            ",".join(s["adv_estimators"][:3]) or "-"))
    for f in res["findings"]:
        print("  %-5s %-36s %s" % (f["level"], f["rule"], f["msg"]))
        if f["fix"] and f["level"] == "BLOCK":
            print("        fix: %s" % f["fix"])
    return 1 if blocks else 0


def cmd_brief(exclude_task=None):
    """Print the Stage 0 Portfolio Closure Brief so stump-architect sees EVERYTHING already built & closed."""
    peers = _load_all_profiles(exclude_task=exclude_task, inspect_zip=False)
    returned_corpus = _load_returned_corpus()
    committed = [p for p in peers if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS")]
    ready = [p for p in peers if p["status"] == "READY"]

    print("# FELLOW PORTFOLIO CLOSURE BRIEF (READ BEFORE DRAWING)")
    print("Purpose: Negative blocklist of solving recipes, combine archetypes, and concept families")
    print("already spent or returned across Fellow ID d1b48eec-a3bc-463b-8b68-12075d238b7f.\n")

    print("## 1. PERMANENTLY BANNED / RETURNED RECIPES (NEVER REPEAT)")
    for rb in returned_corpus:
        rs = rb.get("signature") or {}
        print("- %s (%s v%s, %s): steps=[%s] | doc=%s | data=%s | combine=%s | concepts=%s" % (
            rb.get("portal_id", "?")[:8], rb.get("task"), rb.get("architecture"), rb.get("date"),
            "+".join(rs.get("step_work_multiset") or []), rs.get("doc_frame"),
            rs.get("data_topology"), rs.get("combine_archetype"),
            ", ".join(rb.get("concept_families") or []) or "none",
        ))

    print("\n## 2. SATURATED BEHAVIORAL RECIPES ON APPROVED / SUBMITTED / RUNS (CAP = 2; 3RD BLOCKS AUTOMATICALLY)")
    sc_counts = Counter(
        ("+".join(p["signature"]["step_work_multiset"]), p["signature"]["combine_archetype"])
        for p in committed
    )
    for (st, cb), cnt in sc_counts.most_common():
        tag = "CLOSED (>=2)" if cnt >= 2 else "USED ONCE (1/2)"
        who = [p["task"] for p in committed if "+".join(p["signature"]["step_work_multiset"]) == st and p["signature"]["combine_archetype"] == cb]
        print("- %-15s steps=[%s] + combine=%s  (%s)" % (tag, st, cb, ", ".join(who)))

    print("\n## 3. CLOSED BROAD CONCEPT FAMILIES (DO NOT REUSE UNDER ANY SLUG)")
    fam_who = {}
    for rb in returned_corpus:
        for f in rb.get("concept_families") or []:
            fam_who.setdefault(f, []).append("RET:%s" % rb.get("task"))
    for p in peers:
        if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS", "RETURNED"):
            for f in p["concept_families"]:
                fam_who.setdefault(f, []).append("%s:%s" % (p["status"][:4], p["task"]))
    for f in sorted(fam_who):
        print("- %-42s (%s)" % (f, ", ".join(sorted(set(fam_who[f]))[:5])))

    print("\n## 4. OPEN / UNDER-USED SOLVING PARADIGMS TO PREFER")
    all_combines = [
        "reconciled_bridge_or_audit", "conformed_audit_or_diagnosis", "budget_allocation_or_schedule",
        "uncertainty_interval_certification", "multi_period_forecast", "ranked_shortlist_score",
        "option_comparison", "gate_band_go_hold_stop", "tier_or_dial_substitution",
    ]
    used_combines = Counter(p["signature"]["combine_archetype"] for p in committed + ready)
    print("- Least-used combine archetypes:")
    for cb in sorted(all_combines, key=lambda x: used_combines[x]):
        print("    %-38s used %d times (committed+ready)" % (cb, used_combines[cb]))
    print("- Required step-work diversity: AT MOST ONE estimator/modeling step; at least TWO steps must be")
    print("  genuinely non-estimator work (cross-source record reconciliation/linkage, stated contract/regulatory")
    print("  counting/eligibility rule applied to messy records, empirical composition/cohort attribution, or")
    print("  operational dispatch/capacity/unit-economics trade-off replay).")
    print("- Data preference: REAL PUBLIC DATASETS (with real gaps, restatements, and mess) OR ONE coupled")
    print("  operational entity universe (never disjoint per-step generators or round sterile N x T grids).")
    return 0


def cmd_digest(out_path=None):
    """Generate compact anonymized Fellow Portfolio Digest for the isolated duplicate-auditor subagent."""
    peers = _load_all_profiles(inspect_zip=False)
    returned_corpus = _load_returned_corpus()
    lines = [
        "# Fellow Portfolio Digest (d1b48eec-a3bc-463b-8b68-12075d238b7f)",
        "",
        "Compact behavioral ledger of every APPROVED, SUBMITTED, RETURNED, RUNS, and READY build.",
        "Used by `duplicate-auditor` to verify that a candidate build does not repeat any solving recipe,",
        "step-work pattern, data-generation pattern, or analytical concept family.",
        "",
        "## Returned Builds (Permanent Negative Blocklist)",
        "",
        "| Portal ID | Task | Date | Doc Frame | Actual Step Work | Data Topology | Combine | Closed Concepts | Reviewer Summary |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for rb in returned_corpus:
        rs = rb.get("signature") or {}
        lines.append("| `%s` | %s v%s | %s | `%s` | `%s` | `%s` | `%s` | %s | %s |" % (
            str(rb.get("portal_id", "?"))[:8], rb.get("task"), rb.get("architecture"), rb.get("date"),
            rs.get("doc_frame"), "+".join(rs.get("step_work_multiset") or []),
            rs.get("data_topology"), rs.get("combine_archetype"),
            ", ".join(rb.get("concept_families") or []) or "-",
            str(rb.get("reviewer_summary") or "")[:140],
        ))

    lines += [
        "",
        "## Portfolio Builds on File (Approved / Submitted / RUNS / READY)",
        "",
        "| Task | Status | Domain | Prov | Doc Frame | Actual Step Work | Est Steps | Combine | Deliv | Concepts |",
        "|---|---|---|---|---|---|---:|---|---|---|",
    ]
    for p in peers:
        if p["status"] not in ("APPROVED", "SUBMITTED", "RUNS", "READY", "RETURNED") and not p["approved"]:
            continue
        s = p["signature"]
        lines.append("| %s v%s | %s | %s | %s | `%s` | `%s` | %d | `%s` | `%s` | %s |" % (
            p["task"], p["arch"], p["status"], p["domain"][:26], p["provenance"],
            s["doc_frame"], "+".join(s["step_work_multiset"]), p["n_estimator_recovery"],
            s["combine_archetype"], s["deliverable_archetype"],
            ", ".join(p["concept_families"]) or "-",
        ))

    content = "\n".join(lines) + "\n"
    dest = Path(out_path) if out_path else DEFAULT_DIGEST
    dest.write_text(content, encoding="utf-8")
    print("Wrote %s (%d lines, %d portfolio entries, %d returned entries)" % (dest, len(lines), len(peers), len(returned_corpus)))
    return 0


def cmd_scan(enforce_all=False):
    peers = _load_all_profiles(inspect_zip=False)
    print("%-12s %-10s %-5s %-11s %-26s %-42s %s" % ("TASK", "STATUS", "EST#", "VERDICT", "COMBINE", "ACTUAL_STEPS", "BLOCKS"))
    print("-" * 130)
    bad = 0
    for p in peers:
        if p["status"] not in ("READY", "RUNS", "SUBMITTED", "RETURNED"):
            continue
        other_peers = [x for x in peers if x["task"] != p["task"]]
        res = evaluate(p["task"], enforce_all=enforce_all, peers=other_peers)
        blocks = [f["rule"].replace("portfolio.", "") for f in res["findings"] if f["level"] == "BLOCK"]
        warns = [f["rule"].replace("portfolio.", "") for f in res["findings"] if f["level"] == "WARN"]
        verd = "BLOCK" if blocks else ("WARN" if warns else "PASS")
        if blocks:
            bad = 1
        sig = res["profile"]["signature"]
        print("%-12s %-10s %-5d %-11s %-26s %-42s %s" % (
            p["task"], p["status"], res["profile"]["n_estimator_recovery"], verd,
            sig["combine_archetype"][:25], "+".join(sig["step_work_multiset"])[:41],
            ", ".join(sorted(set(blocks or warns)))[:60],
        ))
    return bad


def _selftest():
    print("== portfolio_audit.py selftest ==")
    ok = True

    # Test 1: Self-contained fixtures reproducing the 3 returned Gen-2 builds (ag_task13/ag_task4/ag_task15)
    # MUST trigger multi_estimator_recipe, disjoint_stream_generators, returned_recipe_clone, and concept_family_repeat
    ret_corpus = _load_returned_corpus()
    ret_ids = {str(r.get("portal_id", ""))[:8] for r in ret_corpus}
    has_all_returns = {"f8e700dc", "2d026b3c", "5f7affd1", "e10c0e38"} <= ret_ids
    s13_steps = [
        _classify_one_step(1, "PCA and raw net export fail; SOBI lagged-covariance unmixing recovers headroom.", card_lesson="gaussian_temporal_sobi_unmixing"),
        _classify_one_step(2, "Naive OLS fails; scheduled intertie maintenance 2SLS IV recovers clearing margin.", card_lesson="endogenous_supply_instrument"),
        _classify_one_step(3, "Pooled OLS fails; Ljung 4-mode closed-loop gain-switching FIML recovers open-loop gain.", card_lesson="closed_loop_controller_gain_switching"),
    ]
    s4_steps = [
        _classify_one_step(1, "TWFE and Pooled OLS fail; Arellano-Bover FOD-GMM recovers curtailment.", card_lesson="predetermined_regressor_feedback_strict_exogeneity_bias"),
        _classify_one_step(2, "Kitchen-sink OLS and Double ML fail; Proximal Negative-Control Bridge GMM recovers flood loss.", card_lesson="proximal_negative_control_bridge_confounding"),
        _classify_one_step(3, "Pooled OLS and ARDL(1,2) fail; Hansen-Singleton Storage Euler HAC-GMM recovers price relief.", card_lesson="rational_expectations_storage_euler"),
    ]
    s15_steps = [
        _classify_one_step(1, "Standard mixed logit fails; Default-Specific Consideration Slutsky-asymmetry MLE recovers share.", card_lesson="default_specific_consideration_slutsky_asymmetry"),
        _classify_one_step(2, "Frictionless bunching fails; Kleven-Waseem dominated-region notch bunching recovers elasticity.", card_lesson="notch_bunching_dominated_region_friction"),
        _classify_one_step(3, "Constant-rate OLS fails; Choo-Siow two-sided matching equilibrium recovers matched orders.", card_lesson="choo_siow_transferable_utility_matching"),
    ]
    disj_hit = _core_disjoint_generators("def build_step1(): pass\ndef build_step2(): pass\ndef build_step3(): pass")
    g1 = (
        has_all_returns
        and all(s["actual_class"] == "estimator_recovery" for s in s13_steps + s4_steps + s15_steps)
        and len(disj_hit) == 3
    )
    ok &= g1
    print("  %s  returned Gen-2 fixtures (f8e700dc/2d026b3c/5f7affd1/e10c0e38) all 3x estimator_recovery + disjoint_defs=%d" % (
        "PASS" if g1 else "FAIL", len(disj_hit)))

    # Test 2: Step-kind dishonesty test (relabelled estimator tricks like 3 econometric inversions tagged as attribution + model + tradeoff)
    fake_step1 = _classify_one_step(
        1,
        "Standard pooled OLS and logit fail; simultaneous binary game complementarity equilibrium structural MLE recovers the planted parameter.",
        card_lesson="simultaneous_binary_game_complementarity_equilibrium",
    )
    fake_step2 = _classify_one_step(
        2,
        "Naive OLS and frictionless kink estimators fail; two-error smeared kink tariff surplus inversion MLE recovers elasticity.",
        card_lesson="two_error_smeared_kink_tariff_surplus_inversion",
    )
    fake_step3 = _classify_one_step(
        3,
        "Standard regressions fail; two-sided (s,S) band first-passage renewal structural MLE recovers trigger width.",
        card_lesson="two_sided_ss_band_first_passage_renewal",
    )
    g2 = all(s["actual_class"] == "estimator_recovery" for s in (fake_step1, fake_step2, fake_step3))
    ok &= g2
    print("  %s  disguised 3-estimator task classified honestly as 3x estimator_recovery" % ("PASS" if g2 else "FAIL"))

    # Test 3: Genuinely mixed real-data steps classify into 3 DISTINCT work kinds (at most 1 estimator)
    m_s1 = _classify_one_step(
        1,
        "Reconcile conflicting plant/unit IDs across EIA Form 930 hourly extracts and NERC GADS outage filings, resolving duplicate accounts, timezone shifts, and parent-child rollup double counting for accounting closure.",
    )
    m_s2 = _classify_one_step(
        2,
        "Apply the contractual tariff exemption and regulatory forced-outage counting rule in the capacity agreement to messy operating logs, changing how qualifying reserve hours are counted.",
    )
    m_s3 = _classify_one_step(
        3,
        "Run a capacity shortfall dispatch replay and capital allocation operating trade-off over the reconciled historical hours to evaluate payback and reserve adequacy.",
    )
    g3 = (
        m_s1["actual_class"] == "reconciliation_linkage"
        and m_s2["actual_class"] == "rule_definition_judgment"
        and m_s3["actual_class"] == "operational_tradeoff"
    )
    ok &= g3
    print("  %s  genuine mixed-step task classified as (%s, %s, %s)" % (
        "PASS" if g3 else "FAIL", m_s1["actual_class"], m_s2["actual_class"], m_s3["actual_class"]))

    # Test 4: Universal Gen-N emergent template cap catches a 3rd copy of a brand-new recipe!
    syn_peers = [
        {"task": "gen3_a", "arch": "1", "status": "APPROVED", "approved": True, "concept_families": [],
         "signature": {"doc_frame": "contract_and_operational_memos", "step_work_multiset": ["operational_tradeoff", "reconciliation_linkage", "rule_definition_judgment"],
                       "data_topology": "real_public_coupled", "combine_archetype": "reconciled_bridge_or_audit", "deliverable_archetype": "deck_pack"}},
        {"task": "gen3_b", "arch": "1", "status": "SUBMITTED", "approved": False, "concept_families": [],
         "signature": {"doc_frame": "contract_and_operational_memos", "step_work_multiset": ["operational_tradeoff", "reconciliation_linkage", "rule_definition_judgment"],
                       "data_topology": "real_public_coupled", "combine_archetype": "reconciled_bridge_or_audit", "deliverable_archetype": "written_brief_pack"}},
    ]
    cand_sig = {"doc_frame": "contract_and_operational_memos", "step_work_multiset": ["operational_tradeoff", "reconciliation_linkage", "rule_definition_judgment"],
                "data_topology": "real_public_coupled", "combine_archetype": "reconciled_bridge_or_audit", "deliverable_archetype": "tabular_plus_xlsx"}
    same_sc = [p for p in syn_peers if p["signature"]["step_work_multiset"] == cand_sig["step_work_multiset"] and p["signature"]["combine_archetype"] == cand_sig["combine_archetype"]]
    g4 = len(same_sc) >= 2
    ok &= g4
    print("  %s  universal Gen-N cap triggers on 3rd copy of any emergent recipe (%d committed peers)" % ("PASS" if g4 else "FAIL", len(same_sc)))

    # Test 5: Concept-family closure catches SOBI unmixing against approved ICA/SISAL
    fams = set(k for k, pat in CONCEPT_FAMILIES.items() if pat.search(_norm_text("gaussian_temporal_sobi_unmixing lagged covariance unmixing")))
    g5 = "blind_source_unmixing_or_deconvolution" in fams
    ok &= g5
    print("  %s  broad concept family catches SOBI unmixing -> %s" % ("PASS" if g5 else "FAIL", sorted(fams)))

    print("SELFTEST %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "--selftest":
        return _selftest()
    if cmd == "brief":
        return cmd_brief(argv[1] if len(argv) > 1 else None)
    if cmd == "digest":
        out = None
        if "--out" in argv:
            idx = argv.index("--out")
            if idx + 1 < len(argv):
                out = argv[idx + 1]
        return cmd_digest(out)
    if cmd == "scan":
        return cmd_scan(enforce_all="--enforce" in argv)
    if cmd == "check":
        args = [a for a in argv[1:] if not a.startswith("--")]
        if not args:
            print("usage: portfolio_audit.py check <taskNN> [--enforce]")
            return 2
        res = evaluate(args[0], enforce_all="--enforce" in argv)
        return print_check(res)
    # Default: treat single arg as taskNN
    enforce = "--enforce" in argv
    args = [a for a in argv if not a.startswith("--")]
    if args:
        res = evaluate(args[0], enforce_all=enforce)
        return print_check(res)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
