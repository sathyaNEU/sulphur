#!/usr/bin/env python3
"""portfolio_audit.py -- Universal artifact-truth Fellow-Portfolio Skeleton & Emergent-Cluster Duplicate Engine.

    python3 .claude/skills/fingerprint/portfolio_audit.py brief [taskNN]       # Stage 0 Portfolio Closure Brief for stump-architect
    python3 .claude/skills/fingerprint/portfolio_audit.py check taskNN [--enforce]
    python3 .claude/skills/fingerprint/portfolio_audit.py digest [--out PATH]  # Full Skeleton Ledger for duplicate-auditor subagent
    python3 .claude/skills/fingerprint/portfolio_audit.py pairs [t1 t2 ...]    # Pairwise skeleton similarity audit (e.g. parallel builds)
    python3 .claude/skills/fingerprint/portfolio_audit.py scan [--enforce]     # Audit all active tasks across repo
    python3 .claude/skills/fingerprint/portfolio_audit.py --selftest

Core design principles (2026-12-18):
  - Synthetic data mirroring a real production dataset (organic irregular counts, unified entity universe,
    realistic operational mess) is 100% ALLOWED. We audit TASK DESIGN & SOLVING SKELETON, not synthetic origin.
  - Scenario-agnostic: combines (A) unsupervised full-skeleton similarity & proactive portfolio clustering
    across ALL Approved, Submitted, Returned, RUNS, and parallel READY builds (catches ANY Gen-N recipe or
    parallel-session collision BEFORE a reviewer ever flags it), WITH (B) concrete artifact-truth checks
    (per-step actual work classification, step-kind honesty, disjoint per-step mini-world generators,
    sterile round 0%-missingness toy grids, permanent returned-recipe blocklist, broad concept-family closure).
  - Exports corpus/portfolio_skeletons.md containing the COMPLETE domain-free solving skeleton of EVERY
    prior task so the cold `duplicate-auditor` subagent inspects whole skeletons rather than coarse 1-line tags.

Exit 0 on PASS/WARN, exit 1 on any BLOCK. Zero token cost; spawns no agent.
"""
import csv
import hashlib
import io
import json
import math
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
SKELETON_LEDGER = HERE / "corpus" / "portfolio_skeletons.md"
ENFORCE_FROM = "2026-12-17"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import skeleton  # noqa: E402


# ---------------------------------------------------------------------------
# Broad analytical concept families (catches conceptual repeats across synonyms)
# ---------------------------------------------------------------------------
CONCEPT_FAMILIES = {
    "blind_source_unmixing_or_deconvolution": re.compile(
        r"\b(?:sobi|blind\s+source\s+separation|fastica|\bica\b\s+(?:unmix|blind|separat)|"
        r"endmember\s+unmix|mves|sisal|simplex\s+facet|lagged\s+covariance\s+unmix|"
        r"blind\s+deconvolution|non\s+minimum\s+phase|spectral\s+factorization|"
        r"temporal\s+sobi|gaussian\s+temporal\s+sobi|reversed\s+filter\s+deconv)\b",
        re.I,
    ),
    "preferential_state_dependent_sampling": re.compile(
        r"\b(?:state\s+dependent\s+(?:observation|polling|sampling|intensity|visit)|"
        r"preferential\s+(?:sampling|polling|continuous\s+time|killed)|"
        r"killed\s+(?:ou|generator|semigroup)|feynman\s+kac)\b",
        re.I,
    ),
    "warped_fpca_registration": re.compile(
        r"\b(?:warped\s+fpca|amplitude\s+phase\s+registration|non\s+rigid\s+(?:power\s+)?warp)\b",
        re.I,
    ),
    "dynamic_panel_predetermined_gmm": re.compile(
        r"\b(?:arellano\s+(?:bond|bover)|forward\s+orthogonal\s+deviations|\bfod\s+gmm\b|"
        r"predetermined\s+regressor\s+feedback|blundell\s+bond|system\s+gmm)\b",
        re.I,
    ),
    "proximal_negative_control_bridge": re.compile(
        r"\b(?:proximal\s+(?:negative\s+control|outcome\s+bridge|bridge\s+gmm)|"
        r"negative\s+control\s+bridge)\b",
        re.I,
    ),
    "rational_expectations_storage_euler": re.compile(
        r"\b(?:rational\s+expectations\s+storage|hansen\s+singleton|storage\s+euler|"
        r"euler\s+(?:hac\s+)?gmm)\b",
        re.I,
    ),
    "default_attention_slutsky_choice": re.compile(
        r"\b(?:default\s+specific\s+consideration|slutsky\s+asymmetry|"
        r"consideration\s+set\s+slutsky)\b",
        re.I,
    ),
    "notch_or_kink_bunching_friction": re.compile(
        r"\b(?:notch\s+bunching|kink\s+bunching|dominated\s+region\s+(?:friction|bunching)|"
        r"kleven\s+waseem|smeared\s+kink\s+tariff|burtless\s+hausman)\b",
        re.I,
    ),
    "two_sided_matching_equilibrium": re.compile(
        r"\b(?:choo\s+siow|transferable\s+utility\s+matching|"
        r"two\s+sided\s+matching\s+equilibrium)\b",
        re.I,
    ),
    "closed_loop_feedback_control": re.compile(
        r"\b(?:closed\s+loop\s+(?:controller|governor|gain\s+switching|fiml)|"
        r"ljung\s+(?:1974|gain\s+switching|closed\s+loop))\b",
        re.I,
    ),
    "supply_endogeneity_2sls_iv": re.compile(
        r"\b(?:endogenous\s+supply\s+instrument|scheduled\s+intertie\s+(?:derate|maintenance)\s+2sls|"
        r"intertie\s+2sls)\b",
        re.I,
    ),
    "icp_anticausal_ood": re.compile(
        r"\b(?:invariant\s+causal\s+prediction|anti\s+causal\s+(?:shift|echo))\b",
        re.I,
    ),
    "latent_regime_prior_shift_em": re.compile(
        r"\b(?:multidomain\s+latent\s+regime|latent\s+regime\s+prior\s+shift|"
        r"overlapping\s+covariance\s+latent\s+regime)\b",
        re.I,
    ),
    "shared_volatility_tail_copula": re.compile(
        r"\b(?:shared\s+volatility\s+(?:tail\s+)?copula|zero\s+(?:correlation|icc)\s+shared\s+volatility)\b",
        re.I,
    ),
    "power_law_network_tomography": re.compile(
        r"\b(?:power\s+law\s+(?:network|flow|karst)\s+tomography|cao\s+power\s+law)\b",
        re.I,
    ),
    "direct_lingam_causal_order": re.compile(
        r"\b(?:direct\s+lingam|non\s+gaussian\s+causal\s+order)\b",
        re.I,
    ),
    "dynamic_binary_initial_conditions": re.compile(
        r"\b(?:dynamic\s+binary\s+panel\s+initial|heckman\s+wooldridge\s+initial)\b",
        re.I,
    ),
    "time_varying_confounder_gformula": re.compile(
        r"\b(?:time\s+varying\s+confounder\s+feedback\s+gformula|robins\s+(?:sequential\s+)?g\s+formula)\b",
        re.I,
    ),
    "simultaneous_nongaussian_cumulant": re.compile(
        r"\b(?:simultaneous\s+non\s+gaussian\s+(?:cumulant|pml))\b",
        re.I,
    ),
    "twoway_fe_limited_mobility_akm": re.compile(
        r"\b(?:twoway\s+fe\s+limited\s+mobility|kss\s+leave\s+out|akm\s+limited\s+mobility)\b",
        re.I,
    ),
    "simultaneous_binary_game_equilibrium": re.compile(
        r"\b(?:simultaneous\s+binary\s+game|complementarity\s+equilibrium|bresnahan\s+reiss|tamer\s+mle)\b",
        re.I,
    ),
    "first_passage_ss_renewal": re.compile(
        r"\b(?:two\s+sided\s+s\s+s\s+band|first\s+passage\s+renewal|renewal\s+pde)\b",
        re.I,
    ),
    "acf_production_function_ivqr": re.compile(
        r"\b(?:ackerberg\s+caves\s+frazer|structural\s+quantile\s+ivqr|chernozhukov\s+hansen\s+ivqr)\b",
        re.I,
    ),
}

# Patterns indicating a step is a textbook-vs-advanced-estimator parameter-recovery puzzle
_ESTIMATOR_ADVANCED_RE = re.compile(
    r"\b(?:fiml|gmm|fod\s+gmm|hac\s+gmm|proximal\s+bridge|euler\s+gmm|"
    r"sobi|fastica|sisal|mves|lingam|directlingam|icp\b|tail\s+copula|copula\s+mle|"
    r"blind\s+deconvolution|warped\s+fpca|feynman\s+kac|killed\s+ou|"
    r"choo\s+siow|notch\s+bunching|kink\s+bunching|kleven\s+waseem|slutsky\s+asymmetry|"
    r"heckman\s+wooldridge|robins\s+g\s+formula|cumulant\s+gmm|non\s+gaussian\s+pml|"
    r"ljung\s+(?:1974|fiml|closed\s+loop)|rigobon|lewbel|ivqr|ackerberg\s+caves\s+frazer|"
    r"kruskal\s+latent\s+class|chinchilla\s+scaling|scaling\s+law\s+inversion|"
    r"latent\s+regime\s+em|gaussian\s+mixture\s+mle|structural\s+mle|structural\s+inversion|"
    r"simultaneous\s+binary\s+game|first\s+passage\s+renewal|smeared\s+kink|burtless\s+hausman|tamer\s+mle|"
    r"fuzzy\s+regression\s+kink|local\s+polynomial\s+regression\s+kink|front\s+door\s+dispersion|"
    r"occupancy\s+deconvolution\s+maximum\s+likelihood|occupancy\s+probability\s+linkage\s+mle|"
    r"berkson\s+collider|aipw\s+iv|quasi\s+maximum\s+likelihood|fragility\s+qmle|"
    r"instrumental\s+variable\s+(?:2sls|gmm|estimator)|scheduled\s+intertie\s+.*2sls|hansens?\s+j)\b",
    re.I,
)
_ESTIMATOR_TEXTBOOK_FOIL_RE = re.compile(
    r"\b(?:pooled\s+ols|naive\s+ols|two\s+way\s+fixed\s+effects|\btwfe\b|"
    r"first\s+differenced\s+ols|kitchen\s+sink\s+ols|ardl\(|"
    r"standard\s+(?:logit|probit|mixed\s+logit)|conditional\s+logit|bivariate\s+probit|"
    r"frictionless\s+bunching|classic(?:al)?\s+2sls|double\s+ml|ridge\s+regression|"
    r"naive\s+pca|standard\s+pca|pooled\s+regression|unadjusted\s+ols|"
    r"garch\(1,\s*1\)|rolling\s+2026\s+volatility|dawid\s+skene|"
    r"textbook\s+estimator|ordinary\s+least\s+squares)\b",
    re.I,
)
_RECONCILIATION_RE = re.compile(
    r"\b(?:reconcil(?:e|ing|iation)|entity\s+linkage|crosswalk|deduplicat(?:e|ion)|"
    r"conflicting\s+(?:sources?|ledgers?|filings?|registers?|extracts?)|"
    r"duplicate\s+accounts?|merged\s+(?:accounts?|entities|depots|clinics|plants)|"
    r"split\s+(?:accounts?|meters?|units?)|accounting\s+closure|tie\s+out|"
    r"unmatched\s+(?:invoices?|lines?|records?|orders?)|grain\s+mismatch|"
    r"restatement\s+vintage|fiscal\s+(?:rollover|calendar\s+alignment)|"
    r"double\s+count(?:ed|ing)|survivorship\s+universe|coverage\s+denominator|"
    r"orphan\s+records?|parent\s+child\s+rollup|chargeback\s+reconciliation|"
    r"omnibus\s+fill|short\s+boxing|waste\s+manifest|mass\s+balance|closed\s+loop\s+reagent)\b",
    re.I,
)
_RULE_DEFINITION_RE = re.compile(
    r"\b(?:eligib(?:le|ility)|statutory\s+(?:definition|rule|exclusion|counting)|"
    r"contract(?:ual)?\s+(?:clause|rule|definition|carve\s+out|exemption|sla|penalty)|"
    r"tariff\s+(?:rule|classification|counting|exemption)|"
    r"accounting\s+(?:definition|recognition|cut\s+off|accrual|basis)|"
    r"plan\s+(?:re\s+definition|definition\s+change|grandfather)|"
    r"regulatory\s+(?:counting|boundary|classification|qualification|exemption)|"
    r"changes?\s+how\s+a\s+quantity\s+is\s+counted|"
    r"scope\s+boundary|inclusion\s+exclusion\s+rule|nerc\s+gads|forced\s+outage\s+class)\b",
    re.I,
)
_ATTRIBUTION_CAUSAL_RE = re.compile(
    r"\b(?:mix\s+vs\s+rate|composition\s+vs|cohort\s+age\s+mix|"
    r"variance\s+bridge|margin\s+bridge|root\s+cause\s+bridge|"
    r"waterfall\s+decomposition|laspeyres|paasche|kitagawa|oaxaca|"
    r"before\s+and\s+after|pre\s+trend|diff\s+in\s+diff|natural\s+experiment|"
    r"placebo\s+group|untreated\s+controls?|causal\s+attribution|onset\s+attribution)\b",
    re.I,
)
_TRADEOFF_OP_RE = re.compile(
    r"\b(?:dispatch\s+replay|queue\s+simulation|inventory\s+reorder|reservoir\s+replay|"
    r"capacity\s+shortfall\s+replay|stress\s+replay|schedule\s+optimization|"
    r"capital\s+allocation|unit\s+economics|ltv\s+to\s+cac|payback\s+period|"
    r"margin\s+counterfactual|bottleneck\s+triage|routing\s+trade\s+off|"
    r"portfolio\s+reallocation|reserve\s+adequacy\s+replay|cash\s+flow\s+bridge|"
    r"breakeven\s+hurdle|operating\s+trade\s+off|net\s+present\s+value)\b",
    re.I,
)

_STATUS_DROP_VALS = {
    "TEST", "CANCELLED", "CANCELED", "SANDBOX", "REPLAY_SYNC", "BENCH_DIAG",
    "DRY_RUN_ABORT", "DUPLICATE", "VOID", "INVALID", "DEBUG", "STAGING", "ARCHIVED_DUP",
}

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

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "by", "can", "could", "did", "do",
    "does", "each", "for", "from", "had", "has", "have", "how", "if", "in", "into", "is", "it",
    "its", "may", "more", "most", "must", "no", "not", "of", "on", "one", "only", "or", "other",
    "our", "out", "over", "per", "should", "so", "some", "such", "than", "that", "the", "their",
    "them", "then", "there", "these", "they", "this", "those", "through", "to", "under", "up",
    "using", "was", "we", "were", "what", "when", "where", "which", "while", "who", "will", "with",
    "would", "fy2026", "fy2027", "fy2028", "fy2029", "2024", "2025", "2026", "2027", "2028", "2029",
    "usd", "cad", "eur", "gbp", "chf", "brl", "czk", "aud", "nzd", "jpy", "sek", "pln", "sgd",
    "million", "thousand", "percent", "basis", "points", "bps", "year", "years", "annual", "annualized",
    "short", "workbook", "spreadsheet", "excel", "slide", "deck", "powerpoint", "csv", "json",
    "supporting", "opening", "behind", "put", "pair", "prepare", "need", "needs", "requires",
}


def _norm_text(s):
    return re.sub(r"[_-]+", " ", str(s or ""))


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


def _md5_file(path):
    p = Path(path)
    if not p.is_file():
        return ""
    h = hashlib.md5()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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
    """Extract clean, NON-BLEEDING per-step text chunks from submission.md (preferred) and DESIGN_NOTE.md."""
    chunks = {}

    # 1. From submission.md ### Independent step N (most authoritative, strictly isolated per step)
    if sub_txt:
        # Restrict strictly to ## Step-by-Step so "How is each model stumped?" doesn't duplicate or bleed
        sbs = _section(sub_txt, "Step-by-Step") or sub_txt
        sub_matches = list(re.finditer(r"^###\s+Independent\s+step\s+(\d+)[^\n]*$", sbs, re.M | re.I))
        for idx, m in enumerate(sub_matches):
            snum = int(m.group(1))
            start = m.start()
            end = sub_matches[idx + 1].start() if idx + 1 < len(sub_matches) else len(sbs)
            next_comb = re.search(r"^###\s+Combine\b", sbs[m.end():end], re.M | re.I)
            if next_comb:
                end = m.end() + next_comb.start()
            chunks[snum] = sbs[start:end].strip()

    # 2. Always attach each step's own single row from DESIGN_NOTE.md ## Independent steps table
    ind = _section(note_txt, "Independent steps")
    for line in ind.splitlines():
        if line.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", line.strip()):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells:
                m = re.search(r"(?:independent\s+)?step\s*(\d+)", cells[0], re.I)
                if m:
                    snum = int(m.group(1))
                    chunks[snum] = (chunks.get(snum, "") + "\n" + " | ".join(cells)).strip()

    # 3. ONLY when submission.md has no Step-by-Step (Stage 2 design mode), attach per-row Results chain
    #    matching strictly by step column (never bleeding across Stump core multi-step paragraphs!)
    if not sub_txt or not re.search(r"^###\s+Independent\s+step\s+\d+", sub_txt, re.M | re.I):
        rc = _section(note_txt, "Results chain")
        for line in rc.splitlines():
            if line.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", line.strip()):
                m = re.search(r"\b(?:independent\s+)?step\s*(\d+)\b|\bS(\d)\b", line, re.I)
                if m:
                    snum = int(m.group(1) or m.group(2))
                    if snum in chunks or snum in (1, 2, 3, 4):
                        chunks[snum] = (chunks.get(snum, "") + "\n" + line.strip()).strip()
        # Also match explicit numbered inline tags `(S1)` / `(1)` inside `Unobserved part:` / `Instruments:`
        sc = _section(note_txt, "Stump core")
        for snum in list(chunks.keys()) or [1, 2, 3]:
            for m in re.finditer(r"\((?:S%d|%d)\)\s*([^;\n]{15,350})" % (snum, snum), sc):
                chunks[snum] = (chunks.get(snum, "") + "\n" + m.group(1)).strip()

    if not chunks:
        chunks = {1: note_txt[:3000], 2: note_txt[3000:6000], 3: note_txt[6000:9000]}
    return dict(sorted(chunks.items()))


def _classify_one_step(step_num, text, core_txt="", card_lesson="", card_mech="", card_move=""):
    """Classify a single independent step's ACTUAL analytical work from its own isolated code + prose."""
    blob = _norm_text("\n".join([text or "", card_lesson or "", card_mech or "", card_move or ""]))
    if core_txt:
        fn_m = re.findall(
            r"^def\s+[a-z0-9_]*(?:step_?%d|s%d_)[a-z0-9_]*\([^)]*\):(?:\n(?:    |\t).*){1,35}" % (step_num, step_num),
            core_txt, re.M | re.I,
        )
        if fn_m:
            blob += "\n" + _norm_text("\n".join(fn_m))

    adv_hits = sorted({m.group(0).lower() for m in _ESTIMATOR_ADVANCED_RE.finditer(blob)})
    foil_hits = sorted({m.group(0).lower() for m in _ESTIMATOR_TEXTBOOK_FOIL_RE.finditer(blob)})
    rec_hits = sorted({m.group(0).lower() for m in _RECONCILIATION_RE.finditer(blob)})
    rule_hits = sorted({m.group(0).lower() for m in _RULE_DEFINITION_RE.finditer(blob)})
    attr_hits = sorted({m.group(0).lower() for m in _ATTRIBUTION_CAUSAL_RE.finditer(blob)})
    trade_hits = sorted({m.group(0).lower() for m in _TRADEOFF_OP_RE.finditer(blob)})

    est_score = 2.2 * len(adv_hits) + 1.1 * len(foil_hits)
    rec_score = 1.7 * len(rec_hits)
    rule_score = 1.7 * len(rule_hits)
    attr_score = 1.5 * len(attr_hits)
    trade_score = 1.6 * len(trade_hits)

    if (len(adv_hits) >= 1 and len(foil_hits) >= 1 and est_score >= max(rec_score, rule_score, trade_score) + 0.8) or (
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

    # Extract concise 1-line summary for Full Skeleton Ledger
    first_line = next((l.strip().lstrip("#").strip() for l in (text or "").splitlines() if l.strip()), "")
    return {
        "step": step_num,
        "summary": first_line[:130],
        "actual_class": cls,
        "adv_estimators": adv_hits[:6],
        "textbook_foils": foil_hits[:5],
        "reconciliation_cues": rec_hits[:5],
        "rule_cues": rule_hits[:5],
        "attribution_cues": attr_hits[:5],
        "tradeoff_cues": trade_hits[:5],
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
        status_idx = [i for i, h in enumerate(header) if any(k in h.lower() for k in ("status", "state", "flag", "record_type"))]
        id_cols = [
            (i, h.lower().strip())
            for i, h in enumerate(header)
            if any(h.lower().strip().endswith(suf) for suf in (
                "_id", "_code", "_key", "block_id", "parcel_id", "node_id", "site_id", "customer_id",
                "account_id", "plant_id", "unit_id", "metro_name", "bank_id", "station_id", "ticker", "asset_id",
            ))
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
        is_exact_round = (
            (clean_rows >= 2000 and clean_rows % 1000 == 0)
            or clean_rows in (5760, 8760, 17520, 26280, 28800, 35040, 43800, 52560, 65700, 78840, 87600, 105120)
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

    return {
        "files": sorted(set(files)),
        "pdf_texts": pdf_texts,
        "tabular_stats": tabular_stats,
        "table_id_sets": table_id_sets,
    }


def _provenance_class(card, note_txt, meta):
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
    is_calibrated_synth = bool(re.search(r"\b(?:process_mirror|calibrated\s+to|author[- ]simulated|synthetic|simulated\s+from|generated\s+by)\b", blob, re.I))
    has_real_url = bool(_REAL_PUBLIC_PROVENANCE_RE.search(blob))
    if has_real_url and not is_calibrated_synth:
        return "real_public"
    return "production_mirror" if not is_calibrated_synth and not _SYNTH_PROVENANCE_RE.search(blob) else "synthetic_mirror"


def _detect_doc_frame(files, pdf_texts, note_txt):
    fn_low = [f.lower() for f in files]
    brief_low = _section(note_txt, "Build brief").lower()
    all_names = " ".join(fn_low) + "\n" + brief_low
    has_policy_pdf = bool(re.search(r"[\w\-]*(?:charter|policy|standard|directive|governance|schedule|mandate|brief)[\w\-]*\.pdf", all_names))
    has_param_file = bool(re.search(r"[\w\-]*(?:parameter|parameters|envelope|tariff_engineering|track|tier|schedule|rate_cards|capacity_plan)[\w\-]*\.(?:xlsx|json|yaml)", all_names))
    has_contract_or_memo = bool(re.search(r"[\w\-]*(?:contract|agreement|lease|sla|memo|correspondence|email|amendment|filing|notice|minutes|bulletin|charter)[\w\-]*\.(?:pdf|txt|docx|eml|md|html)", all_names))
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
    if re.search(r"\b(?:deploy\s+or\s+hold|deploy.{0,40}hold.{0,40}(?:vertical|lane|model|release))\b", blob, re.S):
        return "release_deploy_hold_gate"
    if re.search(r"\b(?:t025|t050|t075|t100|t125|tier[\s_-]*1.{0,100}tier[\s_-]*2|statutory\s+tier|eight\s+.*tiers|optimal_dial|evaluate_tiers|dial[\s_-]*\d+|capacity\s+ceiling|max_tier_clearing_floor|pick.*tier)\b", blob, re.S) or form_decl in ("dial_or_cap_setting", "max_tier_clearing_floor", "banded_call_on_figure"):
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
    sk = (card or {}).get("skeleton") or {}
    blob = _norm_text("\n".join([
        " ".join(sk.get("lessons") or []),
        " ".join(sk.get("mechanisms") or []),
        " ".join(sk.get("moves") or []),
        str((card or {}).get("driver") or ""),
        str((card or {}).get("driver_concrete") or ""),
        _section(note_txt, "Independent steps"),
        sub_txt[:15000] if sub_txt else "",
        core_txt[:15000] if core_txt else "",
    ]))
    return sorted(fam for fam, pat in CONCEPT_FAMILIES.items() if pat.search(blob))


def _core_disjoint_generators(core_txt):
    if not core_txt:
        return []
    return sorted(set(re.findall(
        r"\bdef\s+(_?(?:sim|simulate|build|gen|generate|make|create|synth|draw)_(?:world|stream|step|archive|pillar|panel|dataset|feed)\s*_?[1234]|_draw_[a-z0-9_]+(?:panel|amendments|stream|archive))\b",
        core_txt, re.I,
    )))


def _skeleton_tokens(card, prompt_txt, step_audits, sig):
    """Build domain-free structural token Counter for unsupervised full-skeleton similarity."""
    sk = (card or {}).get("skeleton") or {}
    # Strip capitalized proper nouns from prompt (keeps business decision verbs & domain concepts)
    p_clean = re.sub(r"\b[A-Z][a-zA-Z0-9\-]+(?:\s+[A-Z][a-zA-Z0-9\-]+)*\b", " ", prompt_txt or "")
    raw_parts = [
        str((card or {}).get("driver") or ""),
        p_clean,
        " ".join(sk.get("lessons") or []),
        " ".join(sk.get("moves") or []),
        " ".join(sk.get("detection") or []),
        " ".join(sk.get("file_roles") or []),
        str(sk.get("decision_form") or ""),
        str(sk.get("combination_structure") or ""),
        str(sk.get("answer_pattern") or ""),
        " ".join(sig.get("step_work_multiset") or []),
        str(sig.get("doc_frame") or ""),
        str(sig.get("combine_archetype") or ""),
        str(sig.get("deliverable_archetype") or ""),
        " ".join(s.get("summary") or "" for s in step_audits),
    ]
    norm = _norm_text(" ".join(raw_parts)).lower()
    toks = [w for w in re.findall(r"[a-z]{3,}", norm) if w not in _STOPWORDS]
    # Include unigrams + structural bigrams
    c = Counter(toks)
    for a, b in zip(toks, toks[1:]):
        c[a + "_" + b] += 0.6
    return c


def _structural_feature_set(prof):
    """Domain-agnostic structural feature set for Jaccard skeleton comparison."""
    sk = prof.get("card_skeleton") or {}
    sig = prof["signature"]
    feats = {
        "doc:" + str(sig.get("doc_frame") or ""),
        "comb:" + str(sig.get("combine_archetype") or ""),
        "deliv:" + str(sig.get("deliverable_archetype") or ""),
        "data:" + str(sig.get("data_topology") or ""),
        "form:" + str(sk.get("decision_form") or ""),
        "cstruct:" + str(sk.get("combination_structure") or ""),
        "steps:" + "+".join(sig.get("step_work_multiset") or []),
    }
    for r in (sk.get("file_roles") or []):
        if r not in ("primary_record", "governing_standard", "unused_distractor"):
            feats.add("role:" + r)
    for d in (sk.get("detection") or []):
        feats.add("det:" + d)
    for m in (sk.get("moves") or []):
        if m != "variant_sweep_holds_call":
            feats.add("move:" + m)
    return {f for f in feats if not f.endswith(":")}


def extract_profile(task_arg, inspect_zip=True):
    """Extract the full artifact-truth behavioral & structural skeleton profile for one task."""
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

    prov = _provenance_class(card, note_txt, meta)
    disjoint_defs = _core_disjoint_generators(core_txt)
    primary_tabs = [ts for ts in pack_info["tabular_stats"] if ts["file"].lower() not in distractors and ts["clean_rows"] >= 1000]
    sterile_tabs = [ts for ts in primary_tabs if ts["sterile_round_grid"]]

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
            data_topology = "production_mirror_coupled"

    doc_frame = _detect_doc_frame(pack_info["files"], pack_info["pdf_texts"], note_txt)
    combine_arch = _detect_combine_archetype(card, note_txt, sub_txt, core_txt)
    deliv_arch = _detect_deliverable_archetype(card, meta)
    concept_fams = _extract_concept_families(card, note_txt, core_txt, sub_txt)

    sig = {
        "doc_frame": doc_frame,
        "step_work_multiset": actual_classes,
        "data_topology": data_topology,
        "combine_archetype": combine_arch,
        "deliverable_archetype": deliv_arch,
    }

    prof = {
        "task": task,
        "arch": skeleton.arch_num((card or {}).get("architecture") or pj.get("architecture")),
        "status": status or ("APPROVED" if is_appr else "LIVE"),
        "approved": is_appr or status == "APPROVED",
        "drawn": str((card or {}).get("drawn") or pj.get("drawn") or "")[:10],
        "domain": (card or {}).get("domain") or pj.get("domain") or "",
        "subdomain": (card or {}).get("subdomain") or pj.get("subdomain") or "",
        "objective": (card or {}).get("objective") or pj.get("objective") or "",
        "portal_id": pj.get("portal_id") or "",
        "provenance": prov,
        "prompt": prompt_txt.strip(),
        "driver": str((card or {}).get("driver") or "").strip(),
        "layer1": list((card or {}).get("layer1") or []),
        "deliverables": list((card or {}).get("deliverables") or (meta or {}).get("deliverables") or []),
        "card_skeleton": sk,
        "step_audits": step_audits,
        "n_estimator_recovery": n_est,
        "declared_step_kinds": decl_kinds,
        "disjoint_generators": disjoint_defs,
        "sterile_tables": sterile_tabs,
        "primary_table_count": len(primary_tabs),
        "entity_shared_pairs": shared_pairs,
        "entity_total_pairs": total_pairs,
        "signature": sig,
        "concept_families": concept_fams,
        "lessons": lessons,
        "card_present": card is not None,
    }
    prof["skel_tokens"] = _skeleton_tokens(card, prompt_txt, step_audits, sig)
    prof["skel_features"] = _structural_feature_set(prof)
    return prof


def _compute_idf(profiles):
    df = Counter()
    n = max(len(profiles), 1)
    for p in profiles:
        for tok in p["skel_tokens"]:
            df[tok] += 1
    return {tok: math.log((n + 1.0) / (cnt + 1.0)) + 1.0 for tok, cnt in df.items()}


def _tfidf_cosine(toks_a, toks_b, idf):
    if not toks_a or not toks_b:
        return 0.0
    common = set(toks_a) & set(toks_b)
    if not common:
        return 0.0
    dot = sum(toks_a[t] * toks_b[t] * (idf.get(t, 1.0) ** 2) for t in common)
    na = math.sqrt(sum((v * idf.get(t, 1.0)) ** 2 for t, v in toks_a.items()))
    nb = math.sqrt(sum((v * idf.get(t, 1.0)) ** 2 for t, v in toks_b.items()))
    return dot / (na * nb) if (na > 0 and nb > 0) else 0.0


def _skeleton_similarity(pa, pb, idf):
    """Domain-agnostic full-skeleton similarity S(A, B) in [0, 1]."""
    fa, fb = pa["skel_features"], pb["skel_features"]
    jacc = len(fa & fb) / float(len(fa | fb)) if (fa | fb) else 0.0
    cos = _tfidf_cosine(pa["skel_tokens"], pb["skel_tokens"], idf)

    # Same-domain + same-decision-archetype boost (catches parallel collisions like ag_task1 vs dr_task1 and task4 vs task6)
    same_dom = bool(pa["domain"] and pa["domain"] == pb["domain"])
    same_comb = pa["signature"]["combine_archetype"] == pb["signature"]["combine_archetype"]
    dom_boost = 0.0
    if same_dom and same_comb:
        dom_boost = 1.0
    elif same_dom and pa["signature"]["deliverable_archetype"] == pb["signature"]["deliverable_archetype"]:
        dom_boost = 0.45

    # Penalize false similarity when both tasks only had unparsed `other_analytical`
    all_other = (
        set(pa["signature"]["step_work_multiset"]) == {"other_analytical"}
        and set(pb["signature"]["step_work_multiset"]) == {"other_analytical"}
    )
    score = 0.42 * jacc + 0.38 * cos + 0.20 * dom_boost
    if all_other:
        score *= 0.80
    shared_feats = sorted(fa & fb)
    return round(score, 3), round(jacc, 3), round(cos, 3), shared_feats


def _sig_overlap(sig_a, sig_b):
    axes = ("doc_frame", "step_work_multiset", "data_topology", "combine_archetype", "deliverable_archetype")
    return [ax for ax in axes if sig_a.get(ax) == sig_b.get(ax) and sig_a.get(ax)]


def _load_all_profiles(exclude_task=None, inspect_zip=False):
    profiles = []
    for p in sorted(CARDS_DIR.glob("*.json")):
        t = p.stem
        if t == exclude_task or not (REPO / t).is_dir():
            continue
        profiles.append(extract_profile(t, inspect_zip=inspect_zip))
    return profiles


def evaluate(task_arg, enforce_all=False, peers=None):
    """Run all universal portfolio duplicate, skeleton-similarity, and emergent-cluster checks."""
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

    # 1. Multi-estimator factory recipe (actual per-step work -- ignores self-declared labels!)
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
            "and contractual/regulatory rule-counting steps on production-realistic messy records",
        )

    # 2. Step-kind label dishonesty
    dishonest = []
    for s in prof["step_audits"]:
        dk = s.get("declared_kind")
        if dk and dk != "model_or_estimator_choice" and s["actual_class"] == "estimator_recovery":
            dishonest.append(
                "Step %d declared '%s' but artifacts show estimator_recovery (%s vs %s)"
                % (s["step"], dk, "/".join(s["adv_estimators"][:2]) or "estimator", "/".join(s["textbook_foils"][:2]) or "textbook")
            )
    if dishonest:
        add(
            "BLOCK", "portfolio.step_kind_dishonesty",
            "skeleton.step_kinds mislabels estimator-recovery tricks as non-modeling steps: %s" % "; ".join(dishonest),
            "classify steps honestly and rebuild extra estimation steps as genuine linkage, rule-judgment, or operational trade-off work",
        )

    # 3. Disjoint per-step stream/world generators in core.py (unified production-mirror generators PASS!)
    if len(prof["disjoint_generators"]) >= 2:
        add(
            "BLOCK", "portfolio.disjoint_stream_generators",
            "core.py defines %d disjoint per-step stream generators (%s): build ONE unified business-realistic production universe or real public dataset instead of separate per-step mini-worlds"
            % (len(prof["disjoint_generators"]), ", ".join(prof["disjoint_generators"])),
            "unify the data generation around one coupled operational entity/calendar system with shared keys and organic lifecycles",
        )

    # 4. Sterile round 0%-missingness synthetic toy grids (realistic organic synthetic tables PASS!)
    if prof["provenance"] != "real_public" and len(prof["sterile_tables"]) >= 2:
        desc = ", ".join("%s (%d clean rows, %.2f%% missing)" % (x["file"], x["clean_rows"], 100 * x["missing_rate"]) for x in prof["sterile_tables"][:4])
        add(
            "BLOCK", "portfolio.sterile_synthetic_grids",
            "%d primary tables in target.zip are sterile exact round/gap-free grids with 0%% missingness (%s): build business-realistic organic counts, partial-period lifecycles, and real operational gaps"
            % (len(prof["sterile_tables"]), desc),
            "mirror real production data with organic non-round counts, entity entry/exit, unplanned outages/gaps, and real multi-source mess",
        )

    # 5. Returned-recipe permanent negative blocklist (NEVER skip RETURNED tasks!)
    returned_corpus = _load_returned_corpus()
    sig = prof["signature"]
    ret_hits = []
    for rb in returned_corpus:
        rsig = rb.get("signature") or {}
        matched = _sig_overlap(sig, rsig)
        same_steps_and_data = (
            sig["step_work_multiset"] == rsig.get("step_work_multiset")
            and sig["data_topology"] == rsig.get("data_topology")
            and set(sig["step_work_multiset"]) != {"other_analytical"}
        )
        if same_steps_and_data or (len(matched) >= 3 and "step_work_multiset" in matched and set(sig["step_work_multiset"]) != {"other_analytical"}):
            ret_hits.append("%s (%s v%s, %d/5: %s)" % (
                rb.get("portal_id", "?")[:8], rb.get("task"), rb.get("architecture"), len(matched), ", ".join(matched)
            ))
    if ret_hits:
        add(
            "BLOCK", "portfolio.returned_recipe_clone",
            "behavioral solving signature matches %d RETURNED duplicate build(s): %s"
            % (len(ret_hits), "; ".join(ret_hits[:4])),
            "adopt a genuinely different solving paradigm (different step-work mix, unified production records, and fresh decision frame)",
        )

    # 6. Unsupervised Full-Skeleton Similarity & Proactive Parallel/Emergent Cluster Cap (Universal Gen-N Catcher!)
    if peers is None:
        peers = _load_all_profiles(exclude_task=task, inspect_zip=False)
    idf = _compute_idf([prof] + peers)

    active_peers = [p for p in peers if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS", "READY", "RETURNED")]
    committed_peers = [p for p in peers if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS")]

    scored_peers = []
    for p in active_peers:
        sim, jacc, cos, sh = _skeleton_similarity(prof, p, idf)
        scored_peers.append((sim, jacc, cos, p, sh))
    scored_peers.sort(key=lambda x: x[0], reverse=True)

    # 6a. Direct 1-to-1 Full-Skeleton Collision (calibrated on 57-task corpus: distinct pairs <=0.20, real collisions >=0.34)
    direct_clones = [
        x for x in scored_peers
        if x[0] >= 0.33 and (x[3]["approved"] or x[3]["status"] in ("APPROVED", "SUBMITTED", "RUNS", "READY", "RETURNED"))
    ]
    if direct_clones:
        top_desc = "; ".join(
            "%s v%s [%s] (sim=%.2f, jacc=%.2f, cos=%.2f)" % (p["task"], p["arch"], p["status"], s, j, c)
            for s, j, c, p, _ in direct_clones[:3]
        )
        add(
            "BLOCK", "portfolio.skeleton_clone",
            "full solving skeleton closely mirrors existing/parallel Fellow-ID build(s): %s" % top_desc,
            "redesign the solving skeleton (different decision frame, business question structure, step work kinds, and deliverables) so parallel or committed tasks do not collide",
        )

    # 6b. Proactive Emergent Cluster Cap (catches copy #3 of ANY new Gen-N recipe BEFORE any reviewer flags it!)
    cluster_neighbors = [x for x in scored_peers if x[0] >= 0.27 and x[3] in committed_peers]
    if len(cluster_neighbors) >= 2:
        who = ", ".join("%s v%s [%s] (sim=%.2f)" % (p["task"], p["arch"], p["status"], s) for s, _, _, p, _ in cluster_neighbors[:4])
        add(
            "BLOCK", "portfolio.emergent_cluster_cap",
            "proactive Gen-N cluster cap: joins %d committed/in-flight builds with high full-skeleton similarity (%s) -- 3rd copy of an emerging Fellow recipe"
            % (len(cluster_neighbors), who),
            "switch to an under-used solving skeleton, combine archetype, and step-work mix from `portfolio_audit.py brief`",
        )
    elif set(sig["step_work_multiset"]) != {"other_analytical"}:
        same_sc = [
            p for p in committed_peers
            if p["signature"]["step_work_multiset"] == sig["step_work_multiset"]
            and p["signature"]["combine_archetype"] == sig["combine_archetype"]
        ]
        if len(same_sc) >= 2:
            who = ", ".join("%s v%s [%s]" % (p["task"], p["arch"], p["status"]) for p in same_sc[:4])
            add(
                "BLOCK", "portfolio.emergent_cluster_cap",
                "proactive Gen-N cap: %d committed/in-flight builds already share step_work=%s + combine=%s (%s)"
                % (len(same_sc), "+".join(sig["step_work_multiset"]), sig["combine_archetype"], who),
                "vary the step-work combination and combine archetype from `portfolio_audit.py brief`",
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

    # 8. Disguised Gen-1 coded-unit x 3-parallel-same-unit-additive-tracks detector (independent of card label!)
    note_txt_cur = _read_text(_task_dir(task_arg) / "DESIGN_NOTE.md")
    sc_sec = _section(note_txt_cur, "Stump core")
    ind_sec = _section(note_txt_cur, "Independent steps")
    coded_members = sorted(set(re.findall(r"^\|\s*([A-Z]{2,5}(?:[-_][A-Z0-9]{1,4})?)\s*\|", sc_sec, re.M)))
    coded_members = [m for m in coded_members if m not in ("STEP", "ROUTE", "CALL", "LINE", "PASS", "FAIL", "TOTAL")]
    if 4 <= len(coded_members) <= 10 and ind_sec:
        step_rows = [
            l for l in ind_sec.splitlines()
            if l.strip().startswith("|") and re.search(r"independent\s+step\s*\d+", l, re.I)
        ]
        # Count how many independent steps repeat >=4 of the same coded members across parallel rows
        parallel_coded_steps = [
            l for l in step_rows
            if sum(1 for cm in coded_members if re.search(r"\b" + re.escape(cm) + r"\b", l)) >= min(4, len(coded_members))
        ]
        comb_line = ""
        m_c = re.search(r"Combine:(.{0,400})", ind_sec + "\n" + sc_sec, re.I | re.S)
        if m_c:
            comb_line = m_c.group(1)
        has_additive_per_unit = bool(re.search(
            r"(?:\b[A-Za-z_]\w*_[ui]\s*[\+\-]\s*[A-Za-z_]\w*_[ui]\s*[\+\-]\s*[A-Za-z_]\w*_[ui]|"
            r"\(\s*[A-Za-z_]\w*\s*\+\s*[A-Za-z_]\w*\s*\+\s*[A-Za-z_]\w*\s*\)|"
            r"\bS1[_u]*\s*\+\s*S2[_u]*\s*\+\s*S3[_u]*\b)",
            comb_line,
        ))
        if len(parallel_coded_steps) >= 3 and has_additive_per_unit:
            add(
                "BLOCK", "portfolio.coded_unit_parallel_additive_grid",
                "disguised Gen-1 coded-unit additive grid: %d coded units (%s) scored across %d parallel per-unit additive tracks (%s)"
                % (len(coded_members), ", ".join(coded_members[:5]), len(parallel_coded_steps), prof["signature"]["combine_archetype"]),
                "replace the coded-unit x 3-parallel-additive-tracks grid with ONE integrated asymmetric system and heterogeneous non-additive step outputs",
            )

    return {
        "profile": prof,
        "nearest": [
            {"task": p["task"], "arch": p["arch"], "status": p["status"], "sim": s, "jacc": j, "cos": c, "shared": sh[:5]}
            for s, j, c, p, sh in scored_peers[:4]
        ],
        "findings": findings,
    }


def check_audit_report_gate(task_arg):
    """Mechanical Stage 4/5 freshness gate verifying duplicate_audit_report.md has Verdict: UNIQUE + current MD5s."""
    tdir = _task_dir(task_arg)
    task = tdir.name
    rep = tdir / "duplicate_audit_report.md"
    pj = _read_json(tdir / "pipeline.json")
    status = str(pj.get("status") or "").upper()
    drawn = str(pj.get("drawn") or pj.get("updated") or "")[:10]
    strict = (status not in ("APPROVED", "RETIRED")) and (not drawn or drawn >= "2026-12-18")

    # Only enforce pack-mode gate once submission.md and target.zip exist (Stage 4+)
    if not (tdir / "target.zip").is_file() or not (tdir / "submission.md").is_file():
        print("PASS  dup_audit (%s): pre-pack stage (run duplicate-auditor in design mode at Stage 2)" % task)
        return 0

    if not rep.is_file():
        lv = "FAIL" if strict else "WARN"
        print("%s  dup_audit (%s): missing duplicate_audit_report.md (spawn duplicate-auditor in pack mode before READY/upload)" % (lv, task))
        return 1 if strict else 0

    txt = rep.read_text(encoding="utf-8", errors="ignore")
    m_verd = re.search(r"Verdict:\s*(UNIQUE|REVISE|DUPLICATE_BLOCK)", txt, re.I)
    verdict = m_verd.group(1).upper() if m_verd else "MISSING"
    if verdict != "UNIQUE":
        print("FAIL  dup_audit (%s): duplicate_audit_report.md verdict is %s (requires UNIQUE)" % (task, verdict))
        return 1

    # Verify MD5 freshness for prompt.txt and target.zip when recorded in report
    cur_p = _md5_file(tdir / "prompt.txt")
    cur_z = _md5_file(tdir / "target.zip")
    stale = []
    if cur_p and cur_p not in txt:
        stale.append("prompt.txt md5 %s not stamped in report" % cur_p[:8])
    if cur_z and cur_z not in txt:
        stale.append("target.zip md5 %s not stamped in report" % cur_z[:8])
    if stale:
        lv = "FAIL" if strict else "WARN"
        print("%s  dup_audit (%s): duplicate_audit_report.md is stale (%s); re-run duplicate-auditor in pack mode" % (lv, task, "; ".join(stale)))
        return 1 if strict else 0

    print("PASS  dup_audit (%s): Verdict: UNIQUE (prompt.txt %s and target.zip %s verified)" % (task, cur_p[:8], cur_z[:8]))
    return 0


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
    for n in res.get("nearest") or []:
        print("  nearest:   %s v%s [%s] sim=%.2f (jacc=%.2f, cos=%.2f)" % (
            n["task"], n["arch"], n["status"], n["sim"], n["jacc"], n["cos"]))
    for f in res["findings"]:
        print("  %-5s %-36s %s" % (f["level"], f["rule"], f["msg"]))
        if f["fix"] and f["level"] == "BLOCK":
            print("        fix: %s" % f["fix"])
    return 1 if blocks else 0


def cmd_brief(exclude_task=None):
    """Print the Stage 0 Portfolio Closure Brief (with anonymized closed clusters & open solving routes)."""
    peers = _load_all_profiles(exclude_task=exclude_task, inspect_zip=False)
    returned_corpus = _load_returned_corpus()
    committed = [p for p in peers if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS")]
    ready = [p for p in peers if p["status"] == "READY"]

    print("# FELLOW PORTFOLIO CLOSURE BRIEF (READ BEFORE DRAWING)")
    print("Purpose: Negative blocklist of solving skeletons, closed clusters, saturated combine archetypes,")
    print("and spent concept families across Fellow ID d1b48eec-a3bc-463b-8b68-12075d238b7f.")
    print("Note: Business-realistic synthetic production data is ALLOWED; repeating solving skeletons is BANNED.\n")

    print("## 1. PERMANENTLY BANNED / RETURNED RECIPES (NEVER REPEAT)")
    for rb in returned_corpus:
        rs = rb.get("signature") or {}
        print("- %s (%s v%s, %s): steps=[%s] | doc=%s | combine=%s | concepts=%s" % (
            rb.get("portal_id", "?")[:8], rb.get("task"), rb.get("architecture"), rb.get("date"),
            "+".join(rs.get("step_work_multiset") or []), rs.get("doc_frame"),
            rs.get("combine_archetype"), ", ".join(rb.get("concept_families") or []) or "none",
        ))

    print("\n## 2. ACTIVE / PARALLEL & COMMITTED DOMAIN+DECISION SLOTS ALREADY OCCUPIED (AVOID PARALLEL COLLISIONS)")
    for p in sorted(committed + ready, key=lambda x: (x["domain"], x["status"], x["task"])):
        if p["status"] in ("APPROVED", "SUBMITTED", "RUNS") or p["drawn"] >= "2026-12-17":
            s = p["signature"]
            print("- %-10s [%-9s] %-30s | combine=%-34s | deliv=%-18s | steps=%s" % (
                p["task"], p["status"], p["domain"][:30], s["combine_archetype"], s["deliverable_archetype"],
                "+".join(s["step_work_multiset"]),
            ))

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
        "reconciled_bridge_or_audit", "multi_period_forecast", "option_comparison",
        "conformed_audit_or_diagnosis", "gate_band_go_hold_stop", "uncertainty_interval_certification",
        "budget_allocation_or_schedule", "ranked_shortlist_score", "tier_or_dial_substitution",
    ]
    used_combines = Counter(p["signature"]["combine_archetype"] for p in committed + ready)
    print("- Combine archetypes (least used first):")
    for cb in sorted(all_combines, key=lambda x: used_combines[x]):
        print("    %-38s used %d times (committed+ready)" % (cb, used_combines[cb]))
    print("- Deliverable diversity warning: avoid defaulting every new build to `xlsx+pptx` (saturated across parallel builds);")
    print("  vary across `docx+xlsx`, `csv+xlsx+py`, `md/pdf+csv+xlsx`, `pptx+xlsx` according to real business use.")
    print("- Step-work rule: AT MOST ONE estimation/modeling step; at least TWO hard steps must be genuinely non-estimator")
    print("  work (cross-source record reconciliation/entity linkage, contractual/regulatory counting/definition judgment,")
    print("  empirical mix/cohort attribution, or operational dispatch/capacity/unit-economics replay).")
    return 0


def cmd_digest(out_path=None):
    """Generate BOTH compact digest (portfolio_digest.md) AND Full Skeleton Ledger (portfolio_skeletons.md)."""
    peers = _load_all_profiles(inspect_zip=False)
    returned_corpus = _load_returned_corpus()

    # 1. Compact summary table
    lines = [
        "# Fellow Portfolio Digest (d1b48eec-a3bc-463b-8b68-12075d238b7f)",
        "",
        "Quick index of all portfolio builds. For complete end-to-end solving skeletons, read `corpus/portfolio_skeletons.md`.",
        "",
        "## Returned Builds (Permanent Negative Blocklist)",
        "",
        "| Portal ID | Task | Date | Doc Frame | Actual Step Work | Combine | Closed Concepts |",
        "|---|---|---|---|---|---|---|",
    ]
    for rb in returned_corpus:
        rs = rb.get("signature") or {}
        lines.append("| `%s` | %s v%s | %s | `%s` | `%s` | `%s` | %s |" % (
            str(rb.get("portal_id", "?"))[:8], rb.get("task"), rb.get("architecture"), rb.get("date"),
            rs.get("doc_frame"), "+".join(rs.get("step_work_multiset") or []),
            rs.get("combine_archetype"), ", ".join(rb.get("concept_families") or []) or "-",
        ))

    lines += [
        "",
        "## Active & Committed Portfolio Builds",
        "",
        "| Task | Status | Domain | Doc Frame | Actual Step Work | Est# | Combine | Deliv | Concepts |",
        "|---|---|---|---|---|---:|---|---|---|",
    ]
    for p in peers:
        if p["status"] not in ("APPROVED", "SUBMITTED", "RUNS", "READY", "RETURNED") and not p["approved"]:
            continue
        s = p["signature"]
        lines.append("| %s v%s | %s | %s | `%s` | `%s` | %d | `%s` | `%s` | %s |" % (
            p["task"], p["arch"], p["status"], p["domain"][:26],
            s["doc_frame"], "+".join(s["step_work_multiset"]), p["n_estimator_recovery"],
            s["combine_archetype"], s["deliverable_archetype"],
            ", ".join(p["concept_families"]) or "-",
        ))

    dest = Path(out_path) if out_path else DEFAULT_DIGEST
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. Full Skeleton Ledger (complete end-to-end solving skeleton of EVERY Approved, Submitted, Returned, RUNS, and recent READY task)
    sk_lines = [
        "# Fellow Portfolio Full Skeleton Ledger (d1b48eec-a3bc-463b-8b68-12075d238b7f)",
        "",
        "Complete end-to-end solving skeletons for cold `duplicate-auditor` inspection (read-only audit reference).",
        "Covers EVERY Approved, Submitted, Returned, RUNS, and active READY build so NO recipe or parallel collision hides behind coarse tags.",
        "",
        "## A. Returned Builds (Permanent Negative Blocklist)",
        "",
    ]
    for rb in returned_corpus:
        sk_lines.append("### RETURNED `%s` (%s v%s, %s)" % (str(rb.get("portal_id", "?"))[:8], rb.get("task"), rb.get("architecture"), rb.get("date")))
        sk_lines.append("- **Reviewer reason:** %s" % rb.get("reviewer_summary"))
        sk_lines.append("- **Returned lessons:** `%s`" % "`, `".join(rb.get("returned_lessons") or []))
        sk_lines.append("- **Closed concept families:** `%s`" % "`, `".join(rb.get("concept_families") or []))
        sk_lines.append("")

    sk_lines.append("## B. Committed (APPROVED / SUBMITTED / RUNS) & Parallel Active Builds")
    sk_lines.append("")
    # Order: APPROVED first, then SUBMITTED, RUNS, recent READY
    order = {"APPROVED": 0, "SUBMITTED": 1, "RUNS": 2, "READY": 3, "RETURNED": 4}
    focus_peers = [
        p for p in peers
        if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS", "RETURNED")
        or (p["status"] == "READY" and (p["drawn"] >= "2026-12-13" or p["task"].startswith(("ag_", "dr_"))))
    ]
    focus_peers.sort(key=lambda p: (order.get(p["status"], 9), p["domain"], p["task"]))

    for p in focus_peers:
        s = p["signature"]
        csk = p["card_skeleton"]
        sk_lines.append("### %s v%s [%s] — `%s` / `%s`" % (p["task"], p["arch"], p["status"], p["domain"], p["objective"]))
        sk_lines.append("- **Decision & Combine:** form=`%s` | combo=`%s` | actual_combine=`%s` | deliv=`%s`" % (
            csk.get("decision_form"), csk.get("combination_structure"), s["combine_archetype"], ", ".join(p["deliverables"]) or s["deliverable_archetype"]
        ))
        if p["prompt"]:
            sk_lines.append("- **Question:** %s" % p["prompt"][:220].replace("\n", " "))
        if p["driver"]:
            sk_lines.append("- **Abstract driver:** %s" % p["driver"][:260].replace("\n", " "))
        sk_lines.append("- **Pack & Hygiene:** doc=`%s` | data=`%s` | roles=`%s` | layer1=%s" % (
            s["doc_frame"], s["data_topology"], ", ".join(csk.get("file_roles") or []),
            "; ".join(str(x)[:60] for x in (p["layer1"] or [])[:3]) or "-"
        ))
        sk_lines.append("- **Skeleton lessons / moves / detection:** lessons=`%s` | moves=`%s` | det=`%s`" % (
            ", ".join(csk.get("lessons") or []), ", ".join(csk.get("moves") or []), ", ".join(csk.get("detection") or [])
        ))
        for sa in p["step_audits"]:
            sk_lines.append("  - **Step %d** (`declared=%s`, `actual=%s`): %s" % (
                sa["step"], sa["declared_kind"], sa["actual_class"], sa["summary"] or "-"
            ))
        if p["concept_families"]:
            sk_lines.append("- **Concept families:** `%s`" % "`, `".join(p["concept_families"]))
        sk_lines.append("")

    SKELETON_LEDGER.write_text("\n".join(sk_lines) + "\n", encoding="utf-8")
    print("Wrote %s (%d lines) and Full Skeleton Ledger %s (%d lines, %d full task skeletons)" % (
        dest, len(lines), SKELETON_LEDGER, len(sk_lines), len(focus_peers)))
    return 0


def cmd_pairs(task_names):
    """Print pairwise full-skeleton similarity matrix among specified tasks (e.g., parallel builds)."""
    all_p = _load_all_profiles(inspect_zip=False)
    idf = _compute_idf(all_p)
    by_name = {p["task"]: p for p in all_p}
    chosen = [by_name[t] for t in task_names if t in by_name]
    print("=== Pairwise Full-Skeleton Similarity Matrix ===")
    for i in range(len(chosen)):
        for j in range(i + 1, len(chosen)):
            pa, pb = chosen[i], chosen[j]
            sim, jacc, cos, sh = _skeleton_similarity(pa, pb, idf)
            flag = "BLOCK (>=0.33)" if sim >= 0.33 else ("WARN (>=0.27)" if sim >= 0.27 else "ok")
            print("  %-10s vs %-10s  sim=%.3f (jacc=%.2f, cos=%.2f)  %-14s  shared=%s" % (
                pa["task"], pb["task"], sim, jacc, cos, flag, ", ".join(sh[:4])))
    print("\n=== Nearest Committed/Returned Portfolio Neighbor per Task ===")
    committed_or_ret = [p for p in all_p if p["approved"] or p["status"] in ("APPROVED", "SUBMITTED", "RUNS", "RETURNED", "READY")]
    for pa in chosen:
        best = []
        for pb in committed_or_ret:
            if pb["task"] == pa["task"]:
                continue
            sim, jacc, cos, sh = _skeleton_similarity(pa, pb, idf)
            best.append((sim, jacc, cos, pb))
        best.sort(key=lambda x: x[0], reverse=True)
        top3 = "; ".join("%s[%s]=%.2f" % (b[3]["task"], b[3]["status"][:4], b[0]) for b in best[:3])
        print("  %-10s -> %s" % (pa["task"], top3))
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

    # Test 1: Self-contained Gen-2 returned fixtures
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
    disj_hit = _core_disjoint_generators("def _draw_adoption_panel(): pass\ndef _draw_metered_panel(): pass\ndef _draw_seat_amendments(): pass")
    g1 = has_all_returns and all(s["actual_class"] == "estimator_recovery" for s in s13_steps + s4_steps + s15_steps) and len(disj_hit) == 3
    ok &= g1
    print("  %s  Gen-2 fixtures + _draw_*_panel disjoint generators caught (disj=%d)" % ("PASS" if g1 else "FAIL", len(disj_hit)))

    # Test 2: Disguised 3-estimator task classified honestly
    fake_s = [
        _classify_one_step(1, "Bivariate probit fails; Tamer MLE simultaneous binary game complementarity equilibrium recovers adoption.", card_lesson="simultaneous_binary_game_complementarity_equilibrium"),
        _classify_one_step(2, "Empirical CDF fails; Burtless-Hausman smeared kink tariff surplus MLE recovers conversion.", card_lesson="two_error_smeared_kink_tariff_surplus_inversion"),
        _classify_one_step(3, "Flat NRR OLS fails; two-sided (s,S) band first-passage renewal PDE inversion recovers expansion.", card_lesson="two_sided_ss_band_first_passage_renewal"),
    ]
    g2 = all(s["actual_class"] == "estimator_recovery" for s in fake_s)
    ok &= g2
    print("  %s  disguised 3-estimator task classified honestly as 3x estimator_recovery" % ("PASS" if g2 else "FAIL"))

    # Test 3: Genuine mixed-step business-realistic task classifies cleanly into 3 distinct non-estimator/1-max work kinds
    m_s1 = _classify_one_step(1, "Reconcile conflicting plant/unit IDs across hourly extracts and outage filings, resolving duplicate accounts, timezone shifts, and parent-child rollup double counting for accounting closure.")
    m_s2 = _classify_one_step(2, "Apply the contractual tariff exemption and regulatory forced-outage counting rule in the capacity agreement to messy operating logs, changing how qualifying reserve hours are counted.")
    m_s3 = _classify_one_step(3, "Run a capacity shortfall dispatch replay and capital allocation operating trade-off over the reconciled historical hours to evaluate payback and reserve adequacy.")
    g3 = (
        m_s1["actual_class"] == "reconciliation_linkage"
        and m_s2["actual_class"] == "rule_definition_judgment"
        and m_s3["actual_class"] == "operational_tradeoff"
    )
    ok &= g3
    print("  %s  genuine mixed-step task classified as (%s, %s, %s)" % (
        "PASS" if g3 else "FAIL", m_s1["actual_class"], m_s2["actual_class"], m_s3["actual_class"]))

    # Test 4: Unsupervised full-skeleton similarity catches parallel-domain skeleton clone (ag_task1-style vs dr_task1-style)
    #         while keeping genuinely distinct tasks well below threshold
    p_a = {
        "domain": "quantitative-finance",
        "card_skeleton": {"decision_form": "dial_or_cap_setting", "combination_structure": "policy_dial_or_rule_optimization",
                          "file_roles": ["primary_record", "second_grain_source", "schedule_or_plan"], "detection": ["second_source_at_other_grain"], "moves": ["flow_impact_qmle"]},
        "signature": {"doc_frame": "policy_pdf_only", "step_work_multiset": ["estimator_recovery", "reconciliation_linkage", "operational_tradeoff"],
                      "data_topology": "production_mirror_coupled", "combine_archetype": "tier_or_dial_substitution", "deliverable_archetype": "deck_pack"},
        "skel_tokens": Counter({"capacity": 3, "ceiling": 2, "equity": 2, "mandate": 2, "flow": 2, "borrow": 2, "fills": 2, "tier": 2, "active": 2, "return": 2}),
    }
    p_a["skel_features"] = _structural_feature_set(p_a)
    p_b = {
        "domain": "quantitative-finance",
        "card_skeleton": {"decision_form": "max_tier_clearing_floor", "combination_structure": "constrained_allocation_or_schedule",
                          "file_roles": ["primary_record", "second_grain_source", "schedule_or_plan"], "detection": ["second_source_at_other_grain"], "moves": ["flow_cross_impact"]},
        "signature": {"doc_frame": "policy_pdf_only", "step_work_multiset": ["estimator_recovery", "reconciliation_linkage", "operational_tradeoff"],
                      "data_topology": "production_mirror_coupled", "combine_archetype": "tier_or_dial_substitution", "deliverable_archetype": "deck_pack"},
        "skel_tokens": Counter({"capacity": 3, "tier": 2, "equity": 2, "mandate": 2, "flow": 2, "borrow": 2, "fills": 2, "active": 2, "return": 2, "floor": 2}),
    }
    p_b["skel_features"] = _structural_feature_set(p_b)
    p_c = {
        "domain": "physical-environmental-sciences",
        "card_skeleton": {"decision_form": "ranked_causes_bridge", "combination_structure": "root_cause_reconciled_bridge",
                          "file_roles": ["primary_record", "reference_register", "event_timeline"], "detection": ["conservation_residual_sign"], "moves": ["closed_loop_mass_balance"]},
        "signature": {"doc_frame": "contract_and_operational_memos", "step_work_multiset": ["causal_attribution_empirical", "operational_tradeoff", "reconciliation_linkage"],
                      "data_topology": "production_mirror_coupled", "combine_archetype": "reconciled_bridge_or_audit", "deliverable_archetype": "written_brief_pack"},
        "skel_tokens": Counter({"sulfur": 3, "emissions": 2, "sector": 2, "bridge": 2, "enforcement": 2, "waste": 2, "manifest": 2, "outfall": 2}),
    }
    p_c["skel_features"] = _structural_feature_set(p_c)
    idf_t = _compute_idf([p_a, p_b, p_c])
    sim_ab, _, _, _ = _skeleton_similarity(p_a, p_b, idf_t)
    sim_ac, _, _, _ = _skeleton_similarity(p_a, p_c, idf_t)
    g4 = sim_ab >= 0.56 and sim_ac < 0.25
    ok &= g4
    print("  %s  unsupervised skeleton similarity catches parallel clone (sim=%.2f) and separates distinct task (sim=%.2f)" % (
        "PASS" if g4 else "FAIL", sim_ab, sim_ac))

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
    if cmd == "pairs":
        return cmd_pairs(argv[1:])
    if cmd == "dup-gate":
        if len(argv) < 2:
            print("usage: portfolio_audit.py dup-gate <taskNN>")
            return 2
        return check_audit_report_gate(argv[1])
    if cmd == "scan":
        return cmd_scan(enforce_all="--enforce" in argv)
    if cmd == "check":
        args = [a for a in argv[1:] if not a.startswith("--")]
        if not args:
            print("usage: portfolio_audit.py check <taskNN> [--enforce]")
            return 2
        res = evaluate(args[0], enforce_all="--enforce" in argv)
        return print_check(res)
    enforce = "--enforce" in argv
    args = [a for a in argv if not a.startswith("--")]
    if args:
        res = evaluate(args[0], enforce_all=enforce)
        return print_check(res)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
