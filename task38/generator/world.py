#!/usr/bin/env python3
"""world.py: Shared Singapore interbank clearing universe constants, registered personas,
deterministic per-file timestamps, metadata.json builder, and exact core.py simulation wrapper
(including bit-for-bit credential lifecycle replay for Stream 3) for task38 Architecture 5.
"""
import calendar
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as C  # noqa: E402

ORG = "Straits Interbank Clearing Pte. Ltd."
ORG_SHORT = "Straits Interbank Clearing"
DIRECTIVE_ID = "SIC-BRC-2028-07"
AS_OF = "2027-12-31"
SINGAPORE_TZ = "Asia/Singapore"
SGT = ZoneInfo(SINGAPORE_TZ)

# Strictly the 5 registered personas from .claude/skills/fingerprint/cards/task38.json
PEOPLE = {
    "chair": "Samantha Hudson",       # Chair, Board Risk Committee
    "cro": "Kieran Francis",          # Chief Risk Officer
    "ops": "Clive Evans",             # Head of Clearing Operations
    "analyst": "Oliver Hutchinson",   # Head of Payment Risk Analytics
    "treasury": "Lucy Hyde",          # Corporate Treasury Control Lead
}

CORRIDOR_META = {
    "B2B_API": "Corporate API Bulk Settlement",
    "ECOM_CARD": "E-Commerce Card Acquiring",
    "FAST_CORP": "FAST Corporate Disbursement",
    "GIG_PAY": "On-Demand Platform Payouts",
    "LUX_ACQ": "High-Value Retail Acquiring",
    "PAYNOW_RET": "PayNow Retail Transfers",
    "SGQR_MERCH": "SGQR Merchant Settlement",
    "TRADE_REM": "Cross-Border Trade Remittance",
    "TREAS_SWEEP": "Corporate Treasury Liquidity Sweep",
}

PARTICIPANT_BANKS = [
    ("BKM_HARBOUR", 0.24),
    ("BKM_TANJONG", 0.20),
    ("BKM_BAYFRONT", 0.18),
    ("BKM_NEWTON", 0.15),
    ("BKM_BUGIS", 0.13),
    ("BKM_KEONG", 0.10),
]

SUB_TIERS = [
    ("TIER_ENTERPRISE", 0.38),
    ("TIER_MIDMARKET", 0.27),
    ("TIER_SME_DIRECT", 0.21),
    ("TIER_GATEWAY_AGG", 0.14),
]

POOL_CURRENCY_PAIRS = {
    "POOL_DOM_INST": ["SGD/SGD", "SGD/MYR", "SGD/IDR"],
    "POOL_MERCH_QR": ["SGD/SGD", "SGD/MYR", "SGD/THB", "SGD/CNH"],
    "POOL_XBORDER": ["SGD/USD", "SGD/EUR", "SGD/CNH", "SGD/HKD", "SGD/JPY"],
    "POOL_CORP_API": ["SGD/USD", "SGD/SGD", "SGD/HKD", "SGD/AUD"],
    "POOL_CARD_DIG": ["SGD/USD", "SGD/SGD", "SGD/EUR", "SGD/GBP"],
    "POOL_TREAS_SWP": ["SGD/USD", "SGD/SGD", "SGD/EUR", "SGD/AUD", "SGD/JPY"],
}

# Exact 12 input pack filenames under task38/target/
FILES = {
    "directive_pdf": "straits_escrow_directive_2028.pdf",
    "schedule_xlsx": "corridor_operating_schedule_2028.xlsx",
    "disputes": "dispute_chargeback_ledger_2025_2027.csv",
    "consortium": "interbank_consortium_benchmark_2025_2027.csv",
    "nostro": "nostro_settlement_suspense_2025_2027.csv",
    "pool_mix": "clearing_pool_corridor_mix_2025_2027.csv",
    "velocity": "velocity_rule_anomaly_panel_2025_2027.csv",
    "batch": "batch_subaccount_settlement_2025_2027.csv",
    "ato": "corp_treasury_ato_monthly_2025_2027.csv",
    "registry": "corp_credential_renewal_registry_2025_2027.csv",
    "dist_leases": "marina_bay_datacentre_leases_2027.csv",
    "dist_fees": "mas_liquidity_facility_fees_2027.csv",
}

DISTRACTOR_FILES = [
    FILES["dist_leases"],
    FILES["dist_fees"],
]

GOLDEN_XLSX = "straits_escrow_audit_2028.xlsx"
GOLDEN_DOCX = "straits_board_remediation_memo_2028.docx"

# Distinct container stamps inside the fiction's valid band (all pack <= 2027-12-31, golden in Jan 2028)
PDF_CREATED = dt.datetime(2027, 12, 16, 10, 14, 22, tzinfo=SGT)
PDF_MODIFIED = dt.datetime(2027, 12, 16, 15, 38, 44, tzinfo=SGT)

# OOXML input container stamps (UTC W3CDTF ending Z, strictly distinct from PDF and all other files)
OFFICE_STAMPS = [
    (
        FILES["schedule_xlsx"],
        PEOPLE["ops"],
        PEOPLE["cro"],
        "2027-12-20T03:22:00Z",
        "2027-12-22T07:49:00Z",
        "Straits Interbank Clearing 2028 Corridor Operating Schedule",
    ),
]

# Distinct CSV export stamps (SGT, strictly on or before 2027-12-31, never colliding)
EXPORT_STAMPS = {
    FILES["dist_leases"]: dt.datetime(2027, 12, 28, 16, 14, 18, tzinfo=SGT),
    FILES["dist_fees"]: dt.datetime(2027, 12, 29, 17, 32, 46, tzinfo=SGT),
    FILES["consortium"]: dt.datetime(2027, 12, 31, 18, 24, 12, tzinfo=SGT),
    FILES["disputes"]: dt.datetime(2027, 12, 31, 19, 11, 36, tzinfo=SGT),
    FILES["pool_mix"]: dt.datetime(2027, 12, 31, 19, 48, 22, tzinfo=SGT),
    FILES["nostro"]: dt.datetime(2027, 12, 31, 20, 29, 54, tzinfo=SGT),
    FILES["velocity"]: dt.datetime(2027, 12, 31, 21, 16, 8, tzinfo=SGT),
    FILES["batch"]: dt.datetime(2027, 12, 31, 21, 53, 40, tzinfo=SGT),
    FILES["ato"]: dt.datetime(2027, 12, 31, 22, 31, 14, tzinfo=SGT),
    FILES["registry"]: dt.datetime(2027, 12, 31, 23, 18, 48, tzinfo=SGT),
}

# Golden deliverable stamps (Jan 2028, minute precision ending :00Z for normalize_docx compatibility)
GOLDEN_XLSX_STAMPS = ("2028-01-04T02:18:00Z", "2028-01-04T08:46:00Z")
GOLDEN_DOCX_STAMPS = ("2028-01-05T01:34:00Z", "2028-01-05T06:22:00Z")


def month_index_to_ym(m_idx):
    """Convert month index (0 = 2025-01, can be negative for pre-2025 issue dates or >= 36 for 2028+) to (year, month)."""
    total_m = 2025 * 12 + int(m_idx)
    year = total_m // 12
    month = (total_m % 12) + 1
    return year, month


def month_end_date(m_idx):
    """Return datetime.date for the last calendar day of month index m_idx."""
    y, mo = month_index_to_ym(m_idx)
    last_d = calendar.monthrange(y, mo)[1]
    return dt.date(y, mo, last_d)


def month_start_date(m_idx):
    """Return datetime.date for the first calendar day of month index m_idx."""
    y, mo = month_index_to_ym(m_idx)
    return dt.date(y, mo, 1)


def _replay_stream3_with_lifecycle(rng):
    """Consume the EXACT same RNG sequence as core.generate_stream3 while capturing every
    account-level credential lifecycle record so the serialized registry CSV reproduces
    core.py's Stream 3 arrays with zero drift.
    """
    leg_exp_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    fido_exp_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    leg_ato_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    fido_ato_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)

    early_events_all = np.zeros(2, dtype=float)
    risk_months_all = np.zeros(2, dtype=float)
    early_events_2yr = np.zeros(2, dtype=float)
    risk_months_2yr = np.zeros(2, dtype=float)

    exp_records = []
    active_dec27_by_corr = []
    lifecycle_rows = []  # dicts of every historical closed and surviving active credential

    for c, cname in enumerate(C.CORRIDORS):
        specs = C.S3_COHORT_SPECS[cname]
        tiers_list, term_list, nom_list = [], [], []
        rem = C.S3_N_ACCTS_PER_CORR
        for idx_s, (tier, term, nlo, nhi, share) in enumerate(specs):
            cnt = rem if idx_s == len(specs) - 1 else int(round(C.S3_N_ACCTS_PER_CORR * share))
            rem -= cnt
            tiers_list.append(np.full(cnt, tier, dtype=int))
            term_list.append(np.full(cnt, term, dtype=int))
            nom_list.append(rng.integers(nlo, nhi + 1, size=cnt))

        tier_arr = np.concatenate(tiers_list)
        term_arr = np.concatenate(term_list)
        nom_arr = np.concatenate(nom_list)
        n_ac = len(tier_arr)
        w_arr = C.S3_EXP_WEIGHT[tier_arr] * C._gamma_mult(rng, 25.0, n_ac)
        tot_w = float(w_arr.sum())

        is_fido = np.zeros(n_ac, dtype=bool)
        in_grace = np.zeros(n_ac, dtype=bool)
        eff_ren = np.full(n_ac, -1, dtype=int)
        cur_nom = nom_arr.copy()
        cur_issue = nom_arr - term_arr
        cur_term = term_arr.copy()
        # Track whether current credential was issued via renewal inside 2025-2027 (risk starts t_issue + 1)
        cur_gen = np.zeros(n_ac, dtype=int)

        for t in range(C.N_MONTHS):
            at_risk = (~is_fido) & (t >= cur_issue) & (cur_nom > t)
            for tr in (0, 1):
                cnt_r = int((at_risk & (tier_arr == tr)).sum())
                risk_months_all[tr] += cnt_r
                if t >= 12:
                    risk_months_2yr[tr] += cnt_r
            u_early = rng.random(n_ac)
            hit_early = at_risk & (u_early < C.S3_H_EARLY[tier_arr])
            for tr in (0, 1):
                cnt_e = int((hit_early & (tier_arr == tr)).sum())
                early_events_all[tr] += cnt_e
                if t >= 12:
                    early_events_2yr[tr] += cnt_e
            if np.any(hit_early):
                for i in np.where(hit_early)[0]:
                    lifecycle_rows.append({
                        "corr_idx": c,
                        "acct_idx": int(i),
                        "tier": int(tier_arr[i]),
                        "auth_type": "LEGACY_KEY",
                        "weight": float(w_arr[i]),
                        "issue_m": int(cur_issue[i]),
                        "term_months": int(cur_term[i]),
                        "nom_exp_m": int(cur_nom[i]),
                        "event_m": int(t),
                        "event_type": "EARLY_REPLACEMENT",
                        "gen": int(cur_gen[i]),
                    })
                    new_term = 36 if int(tier_arr[i]) == 0 else 48
                    cur_issue[i] = t
                    cur_term[i] = new_term
                    cur_nom[i] = t + new_term
                    cur_gen[i] += 1
                    if t >= C.S3_POLICY_START:
                        is_fido[i] = True
                in_grace[hit_early] = False
                eff_ren[hit_early] = -1

            hit_nom = (~is_fido) & (~in_grace) & (cur_nom == t)
            if np.any(hit_nom):
                idxs = np.where(hit_nom)[0]
                u_gr = rng.random(len(idxs))
                takes_grace = u_gr < C.S3_P_GRACE[tier_arr[idxs]]
                on_time = idxs[~takes_grace]
                for i in on_time:
                    exp_records.append((int(tier_arr[i]), int(t), 0, 0, 0, c))
                    lifecycle_rows.append({
                        "corr_idx": c,
                        "acct_idx": int(i),
                        "tier": int(tier_arr[i]),
                        "auth_type": "LEGACY_KEY",
                        "weight": float(w_arr[i]),
                        "issue_m": int(cur_issue[i]),
                        "term_months": int(cur_term[i]),
                        "nom_exp_m": int(cur_nom[i]),
                        "event_m": int(t),
                        "event_type": "ON_TIME_RENEWAL",
                        "gen": int(cur_gen[i]),
                    })
                    new_term = 36 if int(tier_arr[i]) == 0 else 48
                    cur_issue[i] = t
                    cur_term[i] = new_term
                    cur_nom[i] = t + new_term
                    cur_gen[i] += 1
                    if t >= C.S3_POLICY_START:
                        is_fido[i] = True
                deferred = idxs[takes_grace]
                for i in deferred:
                    tr = int(tier_arr[i])
                    d_g = int(rng.choice(C.S3_GRACE_DURS[tr]))
                    in_grace[i] = True
                    eff_ren[i] = t + d_g
                    if t + d_g <= C.N_MONTHS - 1:
                        exp_records.append((tr, int(t), 1, d_g, 0, c))
                    else:
                        exp_records.append((tr, int(t), 1, (C.N_MONTHS - 1) - int(t), 1, c))

            hit_gdone = (~is_fido) & in_grace & (eff_ren == t)
            if np.any(hit_gdone):
                for i in np.where(hit_gdone)[0]:
                    lifecycle_rows.append({
                        "corr_idx": c,
                        "acct_idx": int(i),
                        "tier": int(tier_arr[i]),
                        "auth_type": "LEGACY_KEY",
                        "weight": float(w_arr[i]),
                        "issue_m": int(cur_issue[i]),
                        "term_months": int(cur_term[i]),
                        "nom_exp_m": int(cur_nom[i]),
                        "event_m": int(t),
                        "event_type": "GRACE_DEFERRED_RENEWAL",
                        "gen": int(cur_gen[i]),
                    })
                    new_term = 36 if int(tier_arr[i]) == 0 else 48
                    cur_issue[i] = t
                    cur_term[i] = new_term
                    cur_nom[i] = t + new_term
                    cur_gen[i] += 1
                    if t >= C.S3_POLICY_START:
                        is_fido[i] = True
                in_grace[hit_gdone] = False
                eff_ren[hit_gdone] = -1

            leg_mask = ~is_fido
            leg_exp_c_t[c, t] = float(w_arr[leg_mask].sum() / tot_w)
            fido_exp_c_t[c, t] = float(w_arr[is_fido].sum() / tot_w)

        # Record every account's active standing credential as of 2027-12-31
        for i in range(n_ac):
            if is_fido[i]:
                ev_type = "ACTIVE"
                atype = "FIDO2_HARDWARE"
            elif in_grace[i]:
                ev_type = "ACTIVE_GRACE"
                atype = "LEGACY_KEY"
            else:
                ev_type = "ACTIVE"
                atype = "LEGACY_KEY"
            lifecycle_rows.append({
                "corr_idx": c,
                "acct_idx": int(i),
                "tier": int(tier_arr[i]),
                "auth_type": atype,
                "weight": float(w_arr[i]),
                "issue_m": int(cur_issue[i]),
                "term_months": int(cur_term[i]),
                "nom_exp_m": int(cur_nom[i]),
                "event_m": None,
                "event_type": ev_type,
                "gen": int(cur_gen[i]),
            })

        rem_mask = ~is_fido
        active_dec27_by_corr.append({
            "tiers": tier_arr[rem_mask],
            "nom_exp": cur_nom[rem_mask],
            "weights": w_arr[rem_mask],
            "in_grace": in_grace[rem_mask],
            "tot_w": tot_w,
        })

        base_m_rate = (C.S3_LMAX_2028[c] / 12.0) * (C.VOL_HIST_B[c] / C.VOL_2028_B[c])
        for t in range(C.N_MONTHS):
            if leg_exp_c_t[c, t] > 1e-9:
                leg_ato_c_t[c, t] = base_m_rate * leg_exp_c_t[c, t] * float(C._gamma_mult(rng, 220.0, 1)[0])
            if fido_exp_c_t[c, t] > 1e-9:
                fido_ato_c_t[c, t] = base_m_rate * C.S3_FIDO2_RR * fido_exp_c_t[c, t] * float(C._gamma_mult(rng, 180.0, 1)[0])

    return {
        "leg_exp_c_t": leg_exp_c_t,
        "fido_exp_c_t": fido_exp_c_t,
        "leg_ato_c_t": leg_ato_c_t,
        "fido_ato_c_t": fido_ato_c_t,
        "early_events_all": early_events_all,
        "risk_months_all": risk_months_all,
        "early_events_2yr": early_events_2yr,
        "risk_months_2yr": risk_months_2yr,
        "exp_records": np.array(exp_records, dtype=int),
        "active_dec27_by_corr": active_dec27_by_corr,
        "lifecycle_rows": lifecycle_rows,
    }


def build_world(seed=C.PRIMARY_SEED):
    """Run core.py's exact generators on primary seed and verify bit-for-bit Stream 3 lifecycle replay."""
    rng = np.random.default_rng(seed)
    d1 = C.generate_stream1(rng)
    d2 = C.generate_stream2(rng)

    # Snapshot RNG state before Stream 3 so replay consumes identical draws
    state_s3 = rng.bit_generator.state
    d3 = C.generate_stream3(rng)

    rng3 = np.random.default_rng()
    rng3.bit_generator.state = state_s3
    d3_full = _replay_stream3_with_lifecycle(rng3)

    # Assert exact bit-for-bit identity between core.generate_stream3 and lifecycle replay
    assert np.allclose(d3["leg_exp_c_t"], d3_full["leg_exp_c_t"], atol=1e-12), "leg_exp mismatch"
    assert np.allclose(d3["fido_exp_c_t"], d3_full["fido_exp_c_t"], atol=1e-12), "fido_exp mismatch"
    assert np.allclose(d3["leg_ato_c_t"], d3_full["leg_ato_c_t"], atol=1e-12), "leg_ato mismatch"
    assert np.allclose(d3["fido_ato_c_t"], d3_full["fido_ato_c_t"], atol=1e-12), "fido_ato mismatch"
    assert np.array_equal(d3["early_events_all"], d3_full["early_events_all"]), "early_events_all mismatch"
    assert np.array_equal(d3["risk_months_all"], d3_full["risk_months_all"]), "risk_months_all mismatch"
    assert np.array_equal(d3["exp_records"], d3_full["exp_records"]), "exp_records mismatch"

    e1 = C.estimate_stream1(d1)
    e2 = C.estimate_stream2(d2)
    e3 = C.estimate_stream3(d3)

    # Unify monthly corridor cleared volume across all clearing ledgers onto canonical d1["vol_c_t"]
    # while preserving exact bps rates in Stream 2 and proportional monthly volume scaling in Stream 3.
    v1 = d1["vol_c_t"]
    v2 = d2["vol_c_t"]
    d2_pack = dict(d2)
    d2_pack["vol_c_t"] = v1
    d2_pack["prim_loss_c_t"] = d2["prim_loss_c_t"] * (v1 / v2)
    orig_mu = d2["benign_erp_c_t"] + d2["adv_split_c_t"]
    noise_mult = d2["batch_outflow_c_t"] / orig_mu
    new_adv = d2["adv_split_c_t"] * (v1 / v2)
    d2_pack["adv_split_c_t"] = new_adv
    d2_pack["batch_outflow_c_t"] = (d2["benign_erp_c_t"] + new_adv) * noise_mult

    m_scale = v1 / (C.VOL_HIST_B[:, None] / 12.0)
    d3_pack = dict(d3)
    d3_pack["leg_ato_c_t"] = d3["leg_ato_c_t"] * m_scale
    d3_pack["fido_ato_c_t"] = d3["fido_ato_c_t"] * m_scale

    return {
        "seed": seed,
        "d1": d1,
        "d2": d2,
        "d2_pack": d2_pack,
        "d3": d3,
        "d3_pack": d3_pack,
        "d3_lifecycle": d3_full["lifecycle_rows"],
        "e1": e1,
        "e2": e2,
        "e3": e3,
    }


def build_metadata():
    """Return clean provenance metadata.json (strictly factual, zero author vocabulary or golden figures)."""
    src = (
        f"Simulated operational export for {ORG} "
        "(generator/core.py, generator/world.py, generator/pack.py, generator/docs.py; "
        "no external or public records)."
    )
    lic = "proprietary, internal corporate record"
    return {
        "task": "task38",
        "as_of": AS_OF,
        "organisation": f"{ORG} (Singapore real-time retail and corporate interbank payment clearing switch)",
        "decision": "which payment corridors breach the SGD 20 million 2028 escrow threshold on projected unauthorized anomaly losses",
        "deliverables": [
            "a workbook backing every corridor's 2028 projected loss breakdown from closed records through December 2027",
            "a brief Word memo stating the designated corridors and the supporting evidence for MAS supervisory filing",
        ],
        "stated_inputs": [
            "December 2027",
            "2028",
            "SGD 20 million",
            "20.00",
            "20",
        ],
        "field_terms": [
            "Nostro",
            "MEPS+",
            "FAST",
            "PayNow",
            "SGQR",
            "FIDO2",
            "HSM",
            "escrow",
            "chargeback",
            "suspense",
            "velocity",
            "corridor",
            "MAS",
        ],
        "distractor_files": list(DISTRACTOR_FILES),
        "files": {
            FILES["directive_pdf"]: {
                "covers": f"Board Risk Escrow Directive {DIRECTIVE_ID} establishing 2028 corridor escrow scope and threshold terms",
                "pulled": "2027-12-16",
                "license": lic,
                "source": src,
            },
            FILES["schedule_xlsx"]: {
                "covers": "Approved 2028 corridor operating volume plan, scheduled velocity rule intensities, and FIDO2 effective date",
                "pulled": "2027-12-22",
                "license": lic,
                "source": src,
            },
            FILES["disputes"]: {
                "covers": "Participant bank monthly formal dispute and chargeback loss ledger by payment corridor, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["consortium"]: {
                "covers": "Singapore Interbank Payment Fraud Consortium monthly corridor dispute benchmark, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["nostro"]: {
                "covers": "Event-level interbank Nostro settlement suspense and recovery entries across six clearing pools, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["pool_mix"]: {
                "covers": "Monthly corridor cleared volume routing and share allocations across six Nostro clearing pools, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["velocity"]: {
                "covers": "Monthly single-transfer velocity-rule anomaly loss panel by corridor and merchant sub-tier, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["batch"]: {
                "covers": "Daily sub-threshold batch clearing and sub-account settlement submissions across nine corridors, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["ato"]: {
                "covers": "Monthly corporate treasury account-takeover loss and authentication exposure ledger by corridor, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["registry"]: {
                "covers": "Corporate treasury signing credential issuance, expiry, and renewal registry through December 2027",
                "pulled": "2027-12-31",
                "license": lic,
                "source": src,
            },
            FILES["dist_leases"]: {
                "covers": "Marina Bay and regional data-centre rack lease and colocation power invoices, 2027",
                "pulled": "2027-12-28",
                "license": lic,
                "source": src,
            },
            FILES["dist_fees"]: {
                "covers": "MEPS+ intraday liquidity collateral and standing-facility custody fee schedule, 2027",
                "pulled": "2027-12-29",
                "license": lic,
                "source": src,
            },
        },
    }


if __name__ == "__main__":
    w = build_world()
    print(f"World built cleanly (seed={w['seed']}): {len(w['d3_lifecycle']):,} lifecycle credential rows")
