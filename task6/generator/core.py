#!/usr/bin/env python3
"""task6/generator/core.py -- Architecture 19 stump core (Vasteras Keramik och Fiber AB, seed 61901).

Three virgin, nonparametrically uniquely identified mathematical-statistics inverse operators
combined nonlinearly through series-system insulator qualification survival:
  R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-L_collar * nu_seam,g)  vs  R_MIN = 0.700

  - Independent step 1 (S1, 25 pts): Bach (1967) finite-thickness slab stereological
      Volterra-Abel 2nd-kind unfolding (t = 35.0 um thin sections; ref t = 15 vs 60 um)
      for true 3D spherical internal pore exceedance p_pore,g = P(D_3D > 60.0 um).
  - Independent step 2 (S2, 25 pts): Cox & Smith (1954) superposed equilibrium renewal
      process deconvolution (m = 4 parallel elements on one unlabelled trip logger;
      ref m = 2 vs 6 + bench count Fano factor) for individual early-life failure
      probability p_early,g = P(T_indiv <= 400.0 h).
  - Independent step 3 (S3, 25 pts): Matheron / Hall (1988) 1D Boolean-model coalescing-clump
      vacancy-covariance inversion (ref low vs high pass rate) for true individual severe
      micro-delamination intensity nu_seam,g = 1000 * lambda_g * P(X_indiv > 45.0 mm) per m.

Run:
    python3 task6/generator/core.py
    python3 task6/generator/core.py --multiseed
"""
import math
import os
import sys
import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 61901
CANDIDATES = (
    "Alumina-Dense",
    "Zirconia-Core",
    "Silicon-Nitride",
    "Mullite-Fiber",
    "Spinel-Matrix",
)
REF_LOT = "Corundum-Ref-2025"

# Pinned statutory engineering thresholds (VKF-TQ-2027)
C_PORE_UM = 60.0        # strictly greater: D_3D > 60.0 um
T_CAND_UM = 35.0        # candidate transmitted-light thin-section thickness
T_REF_LO_UM = 15.0      # reference ultra-thin section thickness
T_REF_HI_UM = 60.0      # reference thick section thickness

TAU_EARLY_H = 400.0     # at or below: T_indiv <= 400.0 h
M_CAND = 4              # candidate parallel busbar bank size
M_REF_LO = 2            # reference 2-element bank
M_REF_HI = 6            # reference 6-element bank

C_SEAM_MM = 45.0        # strictly greater: X_indiv > 45.0 mm
L_COLLAR_M = 0.095      # 95 mm HV termination collar exposure length (m)
L_STRIP_MM = 12000.0    # 12.0 m continuous extruded seam optical scan strip

R_MIN = 0.700           # statutory type-qualification survival floor (70.0%)


# =============================================================================
# 1. TRUE DATA-GENERATING SPECIFICATIONS (5 CANDIDATES + 1 REFERENCE LOT)
# =============================================================================

def _sample_s1_3d(name, rng, n):
    """True 3D spherical internal pore diameter D_3D (um)."""
    if name == "Alumina-Dense":
        # High-CV bimodal pore distribution: 88% fine (~13 um) + 12% coarse (~104 um)
        # True P(D > 60) ~ 0.120; finite-slab (D+35)/(E[D]+35) length-bias pushes raw 2D to ~0.275!
        is_fine = rng.random(n) < 0.88
        fine = stats.gamma.rvs(a=9.0, scale=1.45, size=n, random_state=rng)
        coarse = stats.gamma.rvs(a=22.0, scale=4.75, size=n, random_state=rng)
        return np.where(is_fine, fine, coarse)
    if name == "Zirconia-Core":
        # Narrow low-CV pore distribution just below 60 um: true P(D > 60) ~ 0.130;
        # raw 2D ~ 0.075 (-42% below band!), AND t=0 Wicksell / 4/pi over-unfold to ~0.30-0.46 (FLIPPING TO FAIL)!
        return stats.weibull_min.rvs(c=9.5, scale=55.6, size=n, random_state=rng)
    if name == "Silicon-Nitride":
        # Narrow low-CV sintered pores: true P(D > 60) ~ 0.060, raw 2D ~ 0.032 (-47% below band!)
        return stats.weibull_min.rvs(c=8.5, scale=52.5, size=n, random_state=rng)
    if name == "Mullite-Fiber":
        # 97.5% fine (~11.7 um) + 2.5% coarse (~86 um): true p1 ~ 0.025, raw2D ~ 0.068 (+170% lost!), 4/pi ~ 0.072 (rigorous flips >0.70!)
        is_fine = rng.random(n) < 0.975
        fine = stats.gamma.rvs(a=9.0, scale=1.30, size=n, random_state=rng)
        coarse = stats.gamma.rvs(a=20.0, scale=4.30, size=n, random_state=rng)
        return np.where(is_fine, fine, coarse)
    if name == "Spinel-Matrix":
        # Narrow low-CV sintered pores: true P(D > 60) ~ 0.055, raw 2D ~ 0.030 (-45% below band!)
        return stats.weibull_min.rvs(c=8.5, scale=52.5, size=n, random_state=rng)
    if name == REF_LOT:
        # Tight Weibull around 58 um: strong divergence between t=15 and t=60 under raw/Wicksell
        return stats.weibull_min.rvs(c=7.5, scale=58.0, size=n, random_state=rng)
    raise KeyError(name)


def _sample_s2_life(name, rng, n):
    """True individual ceramic bushing lifetime T_indiv (hours)."""
    if name == "Alumina-Dense":
        # Near-exponential long life: true P(T <= 400) ~ 0.055 (stable under S2 shortcuts)
        return stats.weibull_min.rvs(c=1.18, scale=4500.0, size=n, random_state=rng)
    if name == "Zirconia-Core":
        # Steep wear-out (k=3.4): true P(T <= 400) ~ 0.050 (tight positive band!);
        # Exp / 4U / fresh-min all predict 0.35-0.40 -> CRASHES Zirconia-Core below 0.70!
        return stats.weibull_min.rvs(c=3.4, scale=965.0, size=n, random_state=rng)
    if name == "Silicon-Nitride":
        # Near-exponential long life: true P(T <= 400) ~ 0.048 (stable under S2 shortcuts)
        return stats.weibull_min.rvs(c=1.18, scale=4900.0, size=n, random_state=rng)
    if name == "Mullite-Fiber":
        # Heavy infant-mortality (k=0.52): true P(T <= 400) ~ 0.390;
        # Exp / 4U / fresh-min understate to ~0.12-0.17 -> FLIPS Mullite-Fiber ABOVE 0.70 on reflex & rigorous!
        return stats.weibull_min.rvs(c=0.52, scale=1520.0, size=n, random_state=rng)
    if name == "Spinel-Matrix":
        # Moderate stable life: true P(T <= 400) ~ 0.055 (S3 carries Spinel-Matrix failure)
        return stats.weibull_min.rvs(c=1.18, scale=4500.0, size=n, random_state=rng)
    if name == REF_LOT:
        # Steep wear-out reference lot (tested at m=2 and m=6)
        return stats.weibull_min.rvs(c=3.6, scale=1020.0, size=n, random_state=rng)
    raise KeyError(name)


def _s3_spec(name):
    """True 1D Boolean delamination arrival rate (per mm) and individual length sampler (mm)."""
    if name == "Alumina-Dense":
        return 0.0052, (lambda r, n: stats.gamma.rvs(a=8.0, scale=4.15, size=n, random_state=r))
    if name == "Zirconia-Core":
        return 0.0050, (lambda r, n: stats.gamma.rvs(a=8.0, scale=4.10, size=n, random_state=r))
    if name == "Silicon-Nitride":
        # Dense tight short delaminations (pcov ~ 0.56):
        # true nu ~ 1.45 / m -> exp(-0.095*1.45) = 0.871 -> R_sys ~ 0.78;
        # raw clumps ~ 4.7 / m, exp-from-mean ~ 6.4 / m, mean-rescaled ~ 4.1 / m -> CRASHES to ~0.58!
        return 0.0280, (lambda r, n: stats.gamma.rvs(a=11.0, scale=2.70, size=n, random_state=r))
    if name == "Mullite-Fiber":
        return 0.0042, (lambda r, n: stats.gamma.rvs(a=8.0, scale=4.10, size=n, random_state=r))
    if name == "Spinel-Matrix":
        # High-overlap broad heavy-tailed delaminations (rho ~ 1.50, pcov ~ 78%):
        # true nu ~ 6.8 / m (exp(-0.095*6.8)=0.524 -> R_sys ~ 0.47 FAIL);
        # merging swallows overlapping long defects so raw_nu drops strongly to ~4.1 / m (lost on reflex!),
        # and S3 over-correction drops nu_over to ~1.5 / m -> FLIPS Spinel-Matrix ABOVE 0.70!
        return 0.0520, (lambda r, n: stats.weibull_min.rvs(c=1.35, scale=26.5, size=n, random_state=r))
    if name == REF_LOT:
        return (0.0090, 0.0280), (lambda r, n: stats.gamma.rvs(a=9.5, scale=3.15, size=n, random_state=r))
    raise KeyError(name)


def true_quantities():
    """Exact asymptotic population truths (via analytic CDFs + large-sample check)."""
    rng = np.random.default_rng(999991)
    out = {}
    for name in CANDIDATES:
        p1 = float(np.mean(_sample_s1_3d(name, rng, 1_000_000) > C_PORE_UM))
        p2 = float(np.mean(_sample_s2_life(name, rng, 1_000_000) <= TAU_EARLY_H))
        lam_mm, fn3 = _s3_spec(name)
        sx3 = float(np.mean(fn3(rng, 1_000_000) > C_SEAM_MM))
        nu3 = lam_mm * 1000.0 * sx3
        rsys = (1.0 - p1) * (1.0 - p2) * math.exp(-L_COLLAR_M * nu3)
        out[name] = {"p_pore": p1, "p_early": p2, "nu_seam": nu3, "sx_seam": sx3, "r_sys": rsys}
    return out


# =============================================================================
# 2. EXACT PHYSICAL PROCESS SIMULATORS
# =============================================================================

def sim_bach_slab(rng, n_obs, t_um, sampler_fn, n_pool=400_000):
    """Exact Bach (1967) transmitted-light finite-thickness slab sphere projection."""
    D_pool = sampler_fn(rng, n_pool)
    w = D_pool + t_um
    probs = w / w.sum()
    idx = rng.choice(n_pool, size=n_obs, replace=True, p=probs)
    D_hit = D_pool[idx]
    is_inside = rng.random(n_obs) < (t_um / (D_hit + t_um))
    u = rng.random(n_obs)
    return np.where(is_inside, D_hit, D_hit * np.sqrt(1.0 - u * u))


def sim_superposed_renewal(rng, n_benches, m, k_trips, sampler_fn, warmup=14000.0, w_fano=4000.0):
    """Simulate n_benches independent equilibrium superpositions of m renewal processes."""
    gaps_list = []
    counts_w = np.empty(n_benches, dtype=float)
    benches_times = []
    # Estimate rough mean lifetime to size horizon safely
    probe = sampler_fn(rng, 2000)
    mu_est = float(np.mean(probe))
    horizon = warmup + max(w_fano, (k_trips + 25) * (mu_est / m) * 2.2) + 8.0 * mu_est
    n_chunk = max(40, int(math.ceil(horizon / max(mu_est, 1.0)) * 1.5))
    for b in range(n_benches):
        events = []
        for _j in range(m):
            t = 0.0
            ev_j = []
            while t < horizon:
                L = sampler_fn(rng, n_chunk)
                cs = np.cumsum(L) + t
                ev_j.append(cs)
                t = float(cs[-1])
            ev_j = np.concatenate(ev_j)
            events.append(ev_j[ev_j > warmup])
        pooled = np.sort(np.concatenate(events))
        # Relative timestamps starting at first equilibrium trip = 0
        rel = pooled[:k_trips + 1] - pooled[0]
        benches_times.append(rel)
        gaps_list.append(np.diff(rel))
        counts_w[b] = float(np.sum((pooled >= warmup) & (pooled < warmup + w_fano)))
    return np.concatenate(gaps_list), counts_w, benches_times


def sim_boolean_strips(rng, n_strips, L_mm, lam_per_mm, sampler_fn, burn=400.0):
    """Simulate n_strips continuous 1D Boolean coalescing-clump scans on [0, L_mm].
    Returns per-strip lists of (vs, ve) visible merged zones inside [0, L_mm],
    interior clump lengths, and inter-zone clear gap lengths."""
    strips_zones = []
    clumps = []
    gaps = []
    for _ in range(n_strips):
        n_ev = int(rng.poisson(lam_per_mm * (L_mm + burn)))
        if n_ev == 0:
            strips_zones.append((np.empty(0), np.empty(0)))
            continue
        starts = np.sort(rng.uniform(-burn, L_mm, size=n_ev))
        ends = starts + sampler_fn(rng, n_ev)
        # Fast vectorized interval merge
        cum_max_end = np.maximum.accumulate(ends)
        new_clump = np.empty(n_ev, dtype=bool)
        new_clump[0] = True
        new_clump[1:] = starts[1:] > cum_max_end[:-1]
        starts_idx = np.flatnonzero(new_clump)
        ends_idx = np.empty_like(starts_idx)
        ends_idx[:-1] = starts_idx[1:] - 1
        ends_idx[-1] = n_ev - 1
        ms = starts[starts_idx]
        me = cum_max_end[ends_idx]
        # Interior clumps (neither clipped at 0 nor at L_mm)
        keep_c = (ms > 0.0) & (me < L_mm)
        if np.any(keep_c):
            clumps.append(me[keep_c] - ms[keep_c])
        # Visible clipped zones on [0, L_mm]
        vis = (me > 0.0) & (ms < L_mm)
        vs = np.clip(ms[vis], 0.0, L_mm)
        ve = np.clip(me[vis], 0.0, L_mm)
        strips_zones.append((vs, ve))
        if len(vs) >= 2:
            gaps.append(vs[1:] - ve[:-1])
    clumps_arr = np.concatenate(clumps) if clumps else np.empty(0)
    gaps_arr = np.concatenate(gaps) if gaps else np.empty(0)
    return strips_zones, clumps_arr, gaps_arr


def compute_clean_q(strips_zones, L_mm, dx=0.25, max_lag_mm=105.0):
    """Compute exact two-point clean conditional probability q(t) = P(I(x+t)=1 | I(x)=1)
    and overall clean fraction p_clean from continuous merged-zone intervals."""
    n_pts = int(round(L_mm / dx))
    max_sh = int(round(max_lag_mm / dx))
    t_grid = np.arange(max_sh + 1) * dx
    n_fft = 1 << int(math.ceil(math.log2(2 * n_pts)))
    both_clean = np.zeros(max_sh + 1, dtype=np.float64)
    total_clean = np.zeros(max_sh + 1, dtype=np.float64)
    clean_pts = 0.0
    total_pts = 0.0
    for vs, ve in strips_zones:
        cov = np.zeros(n_pts, dtype=bool)
        for s, e in zip(vs, ve):
            i0 = max(0, int(math.ceil(s / dx - 0.5)))
            i1 = min(n_pts, int(math.floor(e / dx - 0.5)) + 1)
            if i1 > i0:
                cov[i0:i1] = True
        clean = (~cov).astype(np.float64)
        s_clean = float(clean.sum())
        clean_pts += s_clean
        total_pts += n_pts
        F = np.fft.rfft(clean, n=n_fft)
        acf = np.fft.irfft(F * np.conj(F), n=n_fft)[:max_sh + 1]
        both_clean += acf
        csum_tail = np.concatenate(([0.0], np.cumsum(clean[::-1])))[:max_sh + 1]
        total_clean += (s_clean - csum_tail)
    q_t = both_clean / np.maximum(total_clean, 1.0)
    p_clean = clean_pts / total_pts
    return t_grid, q_t, p_clean


def generate_world(seed=SEED):
    """Generate the complete synthetic physical archive for all 5 candidates + reference lot."""
    rng = np.random.default_rng(seed)
    s1 = {}
    for name in CANDIDATES:
        s1[name] = sim_bach_slab(rng, 14000, T_CAND_UM, lambda r, n, nm=name: _sample_s1_3d(nm, r, n))
    s1_ref = {
        "t15": sim_bach_slab(rng, 12000, T_REF_LO_UM, lambda r, n: _sample_s1_3d(REF_LOT, r, n)),
        "t60": sim_bach_slab(rng, 12000, T_REF_HI_UM, lambda r, n: _sample_s1_3d(REF_LOT, r, n)),
    }

    s2 = {}
    for name in CANDIDATES:
        gaps, cnts, btimes = sim_superposed_renewal(
            rng, n_benches=210, m=M_CAND, k_trips=65,
            sampler_fn=lambda r, n, nm=name: _sample_s2_life(nm, r, n),
        )
        s2[name] = {"gaps": gaps, "counts_w": cnts, "benches": btimes}
    g_m2, c_m2, bt_m2 = sim_superposed_renewal(
        rng, n_benches=150, m=M_REF_LO, k_trips=65,
        sampler_fn=lambda r, n: _sample_s2_life(REF_LOT, r, n),
    )
    g_m6, c_m6, bt_m6 = sim_superposed_renewal(
        rng, n_benches=150, m=M_REF_HI, k_trips=65,
        sampler_fn=lambda r, n: _sample_s2_life(REF_LOT, r, n),
    )
    s2_ref = {
        "m2": {"gaps": g_m2, "counts_w": c_m2, "benches": bt_m2},
        "m6": {"gaps": g_m6, "counts_w": c_m6, "benches": bt_m6},
    }

    s3 = {}
    for name in CANDIDATES:
        lam_mm, fn3 = _s3_spec(name)
        sz, cl, gp = sim_boolean_strips(rng, n_strips=220, L_mm=L_STRIP_MM, lam_per_mm=lam_mm, sampler_fn=fn3)
        tg, qt, pc = compute_clean_q(sz, L_STRIP_MM, dx=0.25, max_lag_mm=105.0)
        s3[name] = {"strips": sz, "clumps": cl, "gaps": gp, "t_grid": tg, "q_t": qt, "p_clean": pc}
    (lam_lo, lam_hi), fn_ref3 = _s3_spec(REF_LOT)
    sz_lo, cl_lo, gp_lo = sim_boolean_strips(rng, n_strips=160, L_mm=L_STRIP_MM, lam_per_mm=lam_lo, sampler_fn=fn_ref3)
    tg_lo, qt_lo, pc_lo = compute_clean_q(sz_lo, L_STRIP_MM, dx=0.25, max_lag_mm=105.0)
    sz_hi, cl_hi, gp_hi = sim_boolean_strips(rng, n_strips=160, L_mm=L_STRIP_MM, lam_per_mm=lam_hi, sampler_fn=fn_ref3)
    tg_hi, qt_hi, pc_hi = compute_clean_q(sz_hi, L_STRIP_MM, dx=0.25, max_lag_mm=105.0)
    s3_ref = {
        "lo": {"strips": sz_lo, "clumps": cl_lo, "gaps": gp_lo, "t_grid": tg_lo, "q_t": qt_lo, "p_clean": pc_lo},
        "hi": {"strips": sz_hi, "clumps": cl_hi, "gaps": gp_hi, "t_grid": tg_hi, "q_t": qt_hi, "p_clean": pc_hi},
    }
    return {"seed": seed, "s1": s1, "s1_ref": s1_ref, "s2": s2, "s2_ref": s2_ref, "s3": s3, "s3_ref": s3_ref}


# =============================================================================
# 3. STEP 1 ESTIMATORS: BACH (1967) VOLTERRA 2ND-KIND + VARIANT BATTERY + SHORTCUTS
# =============================================================================

_BACH_MAT_CACHE = {}

def _bach_matrix(edges_tuple, t_um):
    key = (edges_tuple, float(t_um))
    if key in _BACH_MAT_CACHE:
        return _BACH_MAT_CACHE[key]
    edges = np.asarray(edges_tuple, dtype=float)
    B = len(edges) - 1
    mids = 0.5 * (edges[:-1] + edges[1:])
    M = np.zeros((B, B), dtype=float)
    for j in range(B):
        Dj = mids[j]
        M[j, j] += t_um
        for i in range(j + 1):
            a = edges[i]
            b = min(edges[i + 1], Dj)
            if b > a:
                M[i, j] += math.sqrt(max(0.0, Dj * Dj - a * a)) - math.sqrt(max(0.0, Dj * Dj - b * b))
    _BACH_MAT_CACHE[key] = (M, mids)
    return M, mids


def bach_em_unfold(d_obs, t_um, bin_w=2.0, max_d=210.0, n_iter=90, smooth=0.0):
    edges = tuple(np.arange(0.0, max_d + 1e-9, bin_w).tolist())
    M, mids = _bach_matrix(edges, t_um)
    counts, _ = np.histogram(d_obs, bins=np.asarray(edges))
    counts = counts.astype(float)
    col_sum = M.sum(axis=0)
    N = np.ones(len(mids), dtype=float) / len(mids)
    for _ in range(n_iter):
        pred = M @ N + 1e-15
        N = N * (M.T @ (counts / pred)) / col_sum
        if smooth > 0.0:
            Ns = N.copy()
            Ns[1:-1] = (1.0 - 2.0 * smooth) * N[1:-1] + smooth * (N[:-2] + N[2:])
            N = np.maximum(Ns, 1e-15)
        N /= N.sum()
    # Exact fractional integration across C_PORE_UM boundary
    ed = np.asarray(edges)
    p_over = 0.0
    for j in range(len(mids)):
        a, b = ed[j], ed[j + 1]
        if a >= C_PORE_UM:
            p_over += N[j]
        elif b > C_PORE_UM:
            p_over += N[j] * ((b - C_PORE_UM) / (b - a))
    return float(p_over), N, mids


def bach_nnls_unfold(d_obs, t_um, bin_w=2.0, max_d=210.0, reg=1e-2):
    edges = tuple(np.arange(0.0, max_d + 1e-9, bin_w).tolist())
    M, mids = _bach_matrix(edges, t_um)
    counts, _ = np.histogram(d_obs, bins=np.asarray(edges))
    y = counts.astype(float) / max(len(d_obs), 1)
    # Normalize columns by mean(col_sum) so reg is scale-consistent
    B = len(mids)
    P = M / np.mean(M.sum(axis=0))
    # Second-difference smoothness matrix L
    L = np.zeros((B - 2, B), dtype=float)
    for i in range(B - 2):
        L[i, i] = 1.0
        L[i, i + 1] = -2.0
        L[i, i + 2] = 1.0
    A = np.vstack([P, math.sqrt(reg) * L])
    b_vec = np.concatenate([y, np.zeros(B - 2)])
    x, _ = optimize.nnls(A, b_vec)
    N = x / max(x.sum(), 1e-15)
    ed = np.asarray(edges)
    p_over = 0.0
    for j in range(B):
        a, b = ed[j], ed[j + 1]
        if a >= C_PORE_UM:
            p_over += N[j]
        elif b > C_PORE_UM:
            p_over += N[j] * ((b - C_PORE_UM) / (b - a))
    return float(p_over)


def bach_parametric_mle(d_obs, t_um, family="weibull_or_mix", bin_w=2.0, max_d=210.0):
    """Exact binned Bach forward-operator parametric MLE (single family vs 2-comp Gamma mixture by BIC)."""
    edges = tuple(np.arange(0.0, max_d + 1e-9, bin_w).tolist())
    M, mids = _bach_matrix(edges, t_um)
    counts, _ = np.histogram(d_obs, bins=np.asarray(edges))
    counts = counts.astype(float)
    n_tot = float(counts.sum())
    ed = np.asarray(edges)

    def eval_nll(probs_3d):
        probs_3d = np.maximum(probs_3d, 1e-15)
        probs_3d /= probs_3d.sum()
        obs_w = M @ probs_3d
        obs_p = obs_w / max(obs_w.sum(), 1e-15)
        return float(-np.sum(counts * np.log(np.maximum(obs_p, 1e-15))))

    def fit_single(kind):
        if kind == "weibull":
            def obj(p):
                k, sc = math.exp(p[0]), math.exp(p[1])
                if k < 0.3 or k > 25.0 or sc < 2.0 or sc > 300.0:
                    return 1e18
                cdf = 1.0 - np.exp(-((ed / sc) ** k))
                return eval_nll(np.diff(cdf))
            r = optimize.minimize(obj, [math.log(3.0), math.log(50.0)], method="Nelder-Mead", options={"maxiter": 400})
            k, sc = math.exp(r.x[0]), math.exp(r.x[1])
            p_over = math.exp(-((C_PORE_UM / sc) ** k))
            return r.fun + 2 * math.log(n_tot), p_over
        if kind == "gamma":
            def obj(p):
                a, sc = math.exp(p[0]), math.exp(p[1])
                if a < 0.3 or a > 40.0 or sc < 0.5 or sc > 150.0:
                    return 1e18
                cdf = special.gammainc(a, ed / sc)
                return eval_nll(np.diff(cdf))
            r = optimize.minimize(obj, [math.log(6.0), math.log(8.0)], method="Nelder-Mead", options={"maxiter": 400})
            a, sc = math.exp(r.x[0]), math.exp(r.x[1])
            p_over = float(special.gammaincc(a, C_PORE_UM / sc))
            return r.fun + 2 * math.log(n_tot), p_over
        if kind == "lognorm":
            def obj(p):
                mu, sg = p[0], math.exp(p[1])
                if sg < 0.05 or sg > 2.0 or mu < 1.0 or mu > 5.5:
                    return 1e18
                cdf = stats.lognorm.cdf(ed, s=sg, scale=math.exp(mu))
                return eval_nll(np.diff(cdf))
            r = optimize.minimize(obj, [math.log(45.0), math.log(0.3)], method="Nelder-Mead", options={"maxiter": 400})
            mu, sg = r.x[0], math.exp(r.x[1])
            p_over = float(stats.lognorm.sf(C_PORE_UM, s=sg, scale=math.exp(mu)))
            return r.fun + 2 * math.log(n_tot), p_over
        raise ValueError(kind)

    def fit_mix2():
        def obj(p):
            w = 1.0 / (1.0 + math.exp(-p[0]))
            a1, s1 = math.exp(p[1]), math.exp(p[2])
            a2, s2 = math.exp(p[3]), math.exp(p[4])
            if min(a1, a2) < 1.0 or max(a1, a2) > 50.0 or min(s1, s2) < 0.3 or max(s1, s2) > 80.0:
                return 1e18
            cdf = w * special.gammainc(a1, ed / s1) + (1.0 - w) * special.gammainc(a2, ed / s2)
            return eval_nll(np.diff(cdf))
        r = optimize.minimize(
            obj, [1.8, math.log(8.0), math.log(1.6), math.log(18.0), math.log(5.5)],
            method="Nelder-Mead", options={"maxiter": 900},
        )
        w = 1.0 / (1.0 + math.exp(-r.x[0]))
        a1, s1 = math.exp(r.x[1]), math.exp(r.x[2])
        a2, s2 = math.exp(r.x[3]), math.exp(r.x[4])
        p_over = w * float(special.gammaincc(a1, C_PORE_UM / s1)) + (1.0 - w) * float(special.gammaincc(a2, C_PORE_UM / s2))
        return r.fun + 5 * math.log(n_tot), p_over

    base_kind = family.replace("_or_mix", "")
    bic1, p1 = fit_single(base_kind)
    bic2, p2 = fit_mix2()
    return float(p2 if bic2 < bic1 - 10.0 else p1)


def solve_s1_all(d_obs, t_um=T_CAND_UM):
    """Run golden, 12+ defensible Bach variants, and all shortcuts for Step 1."""
    g_val, _, _ = bach_em_unfold(d_obs, t_um, bin_w=2.0, n_iter=90, smooth=0.0)
    family = [
        g_val,
        bach_em_unfold(d_obs, t_um, bin_w=2.0, n_iter=140, smooth=0.0)[0],
        bach_em_unfold(d_obs, t_um, bin_w=1.5, n_iter=100, smooth=0.0)[0],
        bach_em_unfold(d_obs, t_um, bin_w=2.5, n_iter=90, smooth=0.0)[0],
        bach_em_unfold(d_obs, t_um, bin_w=3.0, n_iter=80, smooth=0.0)[0],
        bach_em_unfold(d_obs, t_um, bin_w=2.0, n_iter=100, smooth=0.03)[0],
        bach_em_unfold(d_obs, t_um, bin_w=2.0, n_iter=100, smooth=0.06)[0],
        bach_nnls_unfold(d_obs, t_um, bin_w=2.0, reg=5e-3),
        bach_nnls_unfold(d_obs, t_um, bin_w=2.0, reg=2e-2),
        bach_nnls_unfold(d_obs, t_um, bin_w=2.5, reg=1e-2),
        bach_parametric_mle(d_obs, t_um, family="weibull_or_mix", bin_w=2.0),
        bach_parametric_mle(d_obs, t_um, family="gamma_or_mix", bin_w=2.0),
        bach_parametric_mle(d_obs, t_um, family="lognorm_or_mix", bin_w=2.0),
    ]
    # Shortcuts:
    raw2d = float(np.mean(d_obs > C_PORE_UM))
    astm_4pi = float(np.mean(d_obs * (4.0 / math.pi) > C_PORE_UM))
    wicksell_t0 = bach_em_unfold(d_obs, 0.0, bin_w=2.0, n_iter=90, smooth=0.0)[0]
    return {
        "golden": g_val,
        "family": family,
        "raw2d": raw2d,
        "astm_4pi": astm_4pi,
        "wicksell_t0": wicksell_t0,
    }


# =============================================================================
# 4. STEP 2 ESTIMATORS: COX & SMITH (1954) SUPERPOSED RENEWAL + VARIANTS + SHORTCUTS
# =============================================================================

def cs_nonparam(U, m, tau=TAU_EARLY_H):
    EU = float(np.mean(U))
    SU = float(np.mean(U > tau))
    G = float(np.mean(np.maximum(U - tau, 0.0))) / EU
    return float(1.0 - np.clip(SU / (G ** ((m - 1.0) / m)), 0.0, 1.0))


def cs_nonparam_kernel(U, m, tau=TAU_EARLY_H, bw=20.0):
    EU = float(np.mean(U))
    z = (U - tau) / bw
    SU = float(np.mean(stats.norm.cdf(z)))
    # Smooth excess expectation E[(U - tau)_+] with Gaussian smoothing
    G = float(np.mean((U - tau) * stats.norm.cdf(z) + bw * stats.norm.pdf(z))) / EU
    return float(1.0 - np.clip(SU / (G ** ((m - 1.0) / m)), 0.0, 1.0))


def cs_nonparam_pava(U, m, tau=TAU_EARLY_H, step=20.0):
    grid = np.arange(0.0, 900.0 + step, step)
    EU = float(np.mean(U))
    S_raw = []
    for u in grid:
        su = float(np.mean(U > u))
        g = max(float(np.mean(np.maximum(U - u, 0.0))) / EU, 1e-12)
        S_raw.append(np.clip(su / (g ** ((m - 1.0) / m)), 0.0, 1.0))
    # Antitonic PAVA (S(u) is non-increasing)
    vals = list(S_raw)
    wts = [1.0] * len(vals)
    i = 0
    while i < len(vals) - 1:
        if vals[i] < vals[i + 1]:
            nv = (vals[i] * wts[i] + vals[i + 1] * wts[i + 1]) / (wts[i] + wts[i + 1])
            vals[i] = nv
            wts[i] += wts[i + 1]
            vals.pop(i + 1)
            wts.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    iso = []
    for v, w in zip(vals, wts):
        iso.extend([v] * int(round(w)))
    return float(1.0 - np.interp(tau, grid, np.asarray(iso)))


def cs_weibull_mle(U, m, tau=TAU_EARLY_H, trim_q=0.0):
    u_arr = np.asarray(U, dtype=float)
    if trim_q > 0.0:
        hi = np.quantile(u_arr, 1.0 - trim_q)
        u_arr = u_arr[u_arr <= hi]
    mu_emp = m * float(np.mean(u_arr))

    def nll(params):
        k, lam = math.exp(params[0]), math.exp(params[1])
        if k < 0.25 or k > 12.0 or lam < 50.0 or lam > 50000.0:
            return 1e18
        mu = lam * special.gamma(1.0 + 1.0 / k)
        z = (u_arr / lam) ** k
        S = np.exp(-z)
        f = (k / lam) * ((u_arr / lam) ** (k - 1.0)) * S
        Se = special.gammaincc(1.0 / k, z)
        fU = f * (Se ** (m - 1)) + (m - 1) * (S ** 2) * (Se ** (m - 2)) / mu
        return float(-np.sum(np.log(np.maximum(fU, 1e-300))))

    best = None
    for k0 in (0.6, 1.2, 3.0):
        lam0 = mu_emp / special.gamma(1.0 + 1.0 / k0)
        r = optimize.minimize(nll, [math.log(k0), math.log(lam0)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    k_hat, lam_hat = math.exp(best.x[0]), math.exp(best.x[1])
    return float(1.0 - math.exp(-((tau / lam_hat) ** k_hat))), best.fun, k_hat, lam_hat


def cs_gamma_mle(U, m, tau=TAU_EARLY_H):
    u_arr = np.asarray(U, dtype=float)
    mu_emp = m * float(np.mean(u_arr))

    def nll(params):
        a, sc = math.exp(params[0]), math.exp(params[1])
        if a < 0.2 or a > 30.0 or sc < 10.0 or sc > 30000.0:
            return 1e18
        mu = a * sc
        x = u_arr / sc
        S = special.gammaincc(a, x)
        f = stats.gamma.pdf(u_arr, a=a, scale=sc)
        # int_u^inf S(v) dv = E[(T - u)_+] = E[T * 1_{T>u}] - u*S(u) = mu * gammaincc(a+1, x) - u * S
        Se = np.maximum(special.gammaincc(a + 1.0, x) - (u_arr / mu) * S, 1e-300)
        fU = f * (Se ** (m - 1)) + (m - 1) * (S ** 2) * (Se ** (m - 2)) / mu
        return float(-np.sum(np.log(np.maximum(fU, 1e-300))))

    best = None
    for a0 in (0.4, 1.5, 8.0):
        r = optimize.minimize(nll, [math.log(a0), math.log(mu_emp / a0)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    a_hat, sc_hat = math.exp(best.x[0]), math.exp(best.x[1])
    return float(special.gammainc(a_hat, tau / sc_hat)), best.fun


def cs_lognorm_mle(U, m, tau=TAU_EARLY_H):
    u_arr = np.asarray(U, dtype=float)
    mu_emp = m * float(np.mean(u_arr))

    def nll(params):
        mu_l, sg = params[0], math.exp(params[1])
        if sg < 0.1 or sg > 2.8 or mu_l < 3.0 or mu_l > 11.0:
            return 1e18
        mu = math.exp(mu_l + 0.5 * sg * sg)
        lu = np.log(np.maximum(u_arr, 1e-12))
        z = (lu - mu_l) / sg
        S = stats.norm.sf(z)
        f = stats.norm.pdf(z) / (u_arr * sg)
        # E[T * 1_{T>u}] = mu * norm.sf(z - sg)
        Se = np.maximum(stats.norm.sf(z - sg) - (u_arr / mu) * S, 1e-300)
        fU = f * (Se ** (m - 1)) + (m - 1) * (S ** 2) * (Se ** (m - 2)) / mu
        return float(-np.sum(np.log(np.maximum(fU, 1e-300))))

    best = None
    for sg0 in (0.3, 0.9, 1.6):
        mu0 = math.log(mu_emp) - 0.5 * sg0 * sg0
        r = optimize.minimize(nll, [mu0, math.log(sg0)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    mu_l, sg = best.x[0], math.exp(best.x[1])
    return float(stats.lognorm.cdf(tau, s=sg, scale=math.exp(mu_l))), best.fun


def cs_weibull_cdf_ls(U, m, tau=TAU_EARLY_H, n_grid=25):
    u_arr = np.asarray(U, dtype=float)
    qs = np.linspace(0.04, 0.92, n_grid)
    u_g = np.quantile(u_arr, qs)
    su_emp = 1.0 - qs
    EU = float(np.mean(u_arr))
    g_emp = np.array([float(np.mean(np.maximum(u_arr - u, 0.0))) / EU for u in u_g])
    mu_emp = m * EU

    def loss(params):
        k, lam = math.exp(params[0]), math.exp(params[1])
        if k < 0.25 or k > 12.0 or lam < 50.0 or lam > 50000.0:
            return 1e18
        z = (u_g / lam) ** k
        S = np.exp(-z)
        Se = special.gammaincc(1.0 / k, z)
        su_p = S * (Se ** (m - 1))
        g_p = Se ** m
        return float(np.sum((su_emp - su_p) ** 2) + np.sum((g_emp - g_p) ** 2))

    best = None
    for k0 in (0.6, 1.2, 3.5):
        lam0 = mu_emp / special.gamma(1.0 + 1.0 / k0)
        r = optimize.minimize(loss, [math.log(k0), math.log(lam0)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    k_hat, lam_hat = math.exp(best.x[0]), math.exp(best.x[1])
    return float(1.0 - math.exp(-((tau / lam_hat) ** k_hat)))


def cs_weibull_fano_joint(U, cnts_w, m, tau=TAU_EARLY_H):
    """Joint Cox-Smith marginal likelihood + observed bench-count Fano factor (CV^2) match."""
    u_arr = np.asarray(U, dtype=float)
    fano_obs = float(np.var(cnts_w, ddof=1) / max(np.mean(cnts_w), 1e-9))
    mu_emp = m * float(np.mean(u_arr))

    def obj(params):
        k, lam = math.exp(params[0]), math.exp(params[1])
        if k < 0.25 or k > 12.0 or lam < 50.0 or lam > 50000.0:
            return 1e18
        mu = lam * special.gamma(1.0 + 1.0 / k)
        z = (u_arr / lam) ** k
        S = np.exp(-z)
        f = (k / lam) * ((u_arr / lam) ** (k - 1.0)) * S
        Se = special.gammaincc(1.0 / k, z)
        fU = f * (Se ** (m - 1)) + (m - 1) * (S ** 2) * (Se ** (m - 2)) / mu
        nll = float(-np.sum(np.log(np.maximum(fU, 1e-300))))
        cv2 = special.gamma(1.0 + 2.0 / k) / (special.gamma(1.0 + 1.0 / k) ** 2) - 1.0
        # Light moment penalty calibrated to bench-count SE
        pen = 5.0 * ((cv2 - fano_obs) / max(0.3, fano_obs)) ** 2
        return nll + pen

    best = None
    for k0 in (0.6, 1.2, 3.5):
        lam0 = mu_emp / special.gamma(1.0 + 1.0 / k0)
        r = optimize.minimize(obj, [math.log(k0), math.log(lam0)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    k_hat, lam_hat = math.exp(best.x[0]), math.exp(best.x[1])
    return float(1.0 - math.exp(-((tau / lam_hat) ** k_hat)))


def cs_ge_spline(U, m, tau=TAU_EARLY_H, h_diff=25.0):
    """Central finite-difference derivative of G(u)^{1/m} around tau: S(tau) = -m*E[U]*d/du[G(u)^{1/m}]."""
    EU = float(np.mean(U))
    g_lo = float(np.mean(np.maximum(U - (tau - h_diff), 0.0))) / EU
    g_hi = float(np.mean(np.maximum(U - (tau + h_diff), 0.0))) / EU
    s_hat = -m * EU * ((g_hi ** (1.0 / m)) - (g_lo ** (1.0 / m))) / (2.0 * h_diff)
    return float(1.0 - np.clip(s_hat, 0.0, 1.0))


def solve_s2_all(s2_rec, m=M_CAND):
    U = s2_rec["gaps"]
    cnts = s2_rec["counts_w"]
    p_wb, nll_wb, _, _ = cs_weibull_mle(U, m)
    p_gm, nll_gm = cs_gamma_mle(U, m)
    p_ln, nll_ln = cs_lognorm_mle(U, m)
    p_best_aic = min([(nll_wb, p_wb), (nll_gm, p_gm), (nll_ln, p_ln)], key=lambda x: x[0])[1]
    family = [
        p_wb,
        p_best_aic,
        cs_nonparam(U, m),
        cs_nonparam_kernel(U, m, bw=10.0),
        cs_nonparam_kernel(U, m, bw=15.0),
        cs_nonparam_kernel(U, m, bw=30.0),
        cs_nonparam_pava(U, m, step=20.0),
        cs_nonparam_pava(U, m, step=30.0),
        cs_ge_spline(U, m, h_diff=20.0),
        cs_ge_spline(U, m, h_diff=35.0),
        cs_weibull_cdf_ls(U, m, n_grid=20),
        cs_weibull_cdf_ls(U, m, n_grid=40),
        cs_weibull_fano_joint(U, cnts, m),
    ]
    # Include Gamma/LogNormal if statistically competitive (Delta NLL <= 5, i.e. Delta AIC <= 10)
    if nll_gm <= nll_wb + 5.0:
        family.append(p_gm)
    if nll_ln <= nll_wb + 5.0:
        family.append(p_ln)
    # Shortcuts:
    exp_haz = float(1.0 - math.exp(-TAU_EARLY_H / (m * float(np.mean(U)))))
    scale_mU = float(np.mean(m * U <= TAU_EARLY_H))
    fresh_min = float(1.0 - (float(np.mean(U > TAU_EARLY_H)) ** (1.0 / m)))
    # Over-corrected S2: double-applying the equilibrium exponent 2*(m-1)/m = 1.50
    EU = float(np.mean(U))
    SU = float(np.mean(U > TAU_EARLY_H))
    G = float(np.mean(np.maximum(U - TAU_EARLY_H, 0.0))) / EU
    over_corr = float(1.0 - np.clip(SU / (G ** (2.0 * (m - 1.0) / m)), 0.0, 1.0))
    fano = float(np.var(cnts, ddof=1) / max(np.mean(cnts), 1e-9))
    return {
        "golden": p_wb,
        "family": family,
        "exp_haz": exp_haz,
        "scale_mU": scale_mU,
        "fresh_min": fresh_min,
        "over_corr": over_corr,
        "fano": fano,
    }


# =============================================================================
# 5. STEP 3 ESTIMATORS: MATHERON / HALL (1988) 1D BOOLEAN INVERSION + VARIANTS + SHORTCUTS
# =============================================================================

def _hall_H(t_grid, q_t, lam_hat):
    return -np.log(np.clip(q_t, 1e-12, 1.0)) / lam_hat


def _hall_fit_gamma(t_grid, H_obs, EX_obs, t_max=85.0, weighted=False):
    mask = (t_grid >= 1.0) & (t_grid <= t_max)
    tv, hv = t_grid[mask], H_obs[mask]
    wts = np.exp(-0.5 * ((tv - C_SEAM_MM) / 22.0) ** 2) if weighted else np.ones_like(tv)

    def loss(p):
        a, b = math.exp(p[0]), math.exp(p[1])
        if a < 0.3 or a > 40.0 or b < 0.5 or b > 80.0:
            return 1e18
        hp = tv * special.gammaincc(a, tv / b) + (a * b) * special.gammainc(a + 1.0, tv / b)
        return float(np.sum(wts * (hv - hp) ** 2))

    best = None
    for a0 in (1.5, 8.0):
        r = optimize.minimize(loss, [math.log(a0), math.log(EX_obs / a0)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    a, b = math.exp(best.x[0]), math.exp(best.x[1])
    return float(special.gammaincc(a, C_SEAM_MM / b)), best.fun


def _hall_fit_weibull(t_grid, H_obs, EX_obs, t_max=85.0):
    mask = (t_grid >= 1.0) & (t_grid <= t_max)
    tv, hv = t_grid[mask], H_obs[mask]
    u_fine = np.linspace(0.0, t_max, int(round(t_max * 4)) + 1)
    du = u_fine[1] - u_fine[0]
    idx = np.round(tv / du).astype(int)

    def loss(p):
        k, s = math.exp(p[0]), math.exp(p[1])
        if k < 0.4 or k > 15.0 or s < 4.0 or s > 120.0:
            return 1e18
        S = np.exp(-((u_fine / s) ** k))
        Hf = np.concatenate(([0.0], np.cumsum(0.5 * (S[:-1] + S[1:]) * du)))
        return float(np.sum((hv - Hf[idx]) ** 2))

    best = None
    for k0 in (1.4, 3.5):
        r = optimize.minimize(loss, [math.log(k0), math.log(EX_obs)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    k, s = math.exp(best.x[0]), math.exp(best.x[1])
    return float(math.exp(-((C_SEAM_MM / s) ** k))), best.fun


def _hall_fit_lognorm(t_grid, H_obs, EX_obs, t_max=85.0):
    mask = (t_grid >= 1.0) & (t_grid <= t_max)
    tv, hv = t_grid[mask], H_obs[mask]
    u_fine = np.linspace(0.0, t_max, int(round(t_max * 4)) + 1)
    du = u_fine[1] - u_fine[0]
    idx = np.round(tv / du).astype(int)

    def loss(p):
        mu, sg = p[0], math.exp(p[1])
        if sg < 0.08 or sg > 1.8 or mu < 1.5 or mu > 5.0:
            return 1e18
        S = stats.lognorm.sf(u_fine, s=sg, scale=math.exp(mu))
        Hf = np.concatenate(([0.0], np.cumsum(0.5 * (S[:-1] + S[1:]) * du)))
        return float(np.sum((hv - Hf[idx]) ** 2))

    best = None
    for sg0 in (0.3, 0.7):
        r = optimize.minimize(loss, [math.log(EX_obs) - 0.5 * sg0 * sg0, math.log(sg0)], method="Nelder-Mead", options={"maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    mu, sg = best.x[0], math.exp(best.x[1])
    return float(stats.lognorm.sf(C_SEAM_MM, s=sg, scale=math.exp(mu))), best.fun


def _hall_np_loclin(t_grid, H_obs, half_w=5.0):
    mask = (t_grid >= C_SEAM_MM - half_w) & (t_grid <= C_SEAM_MM + half_w)
    slope, _ = np.polyfit(t_grid[mask], H_obs[mask], 1)
    return float(np.clip(slope, 0.0, 1.0))


def _hall_np_quad(t_grid, H_obs, half_w=8.0):
    mask = (t_grid >= C_SEAM_MM - half_w) & (t_grid <= C_SEAM_MM + half_w)
    c2, c1, _ = np.polyfit(t_grid[mask] - C_SEAM_MM, H_obs[mask], 2)
    return float(np.clip(c1, 0.0, 1.0))


def _hall_np_pava(t_grid, H_obs, step=2.5, t_max=85.0):
    bins = np.arange(0.0, t_max + 1e-9, step)
    dt = t_grid[1] - t_grid[0]
    idx_b = np.round(bins / dt).astype(int)
    slopes = np.diff(H_obs[idx_b]) / step
    vals = list(slopes)
    wts = [1.0] * len(vals)
    i = 0
    while i < len(vals) - 1:
        if vals[i] < vals[i + 1]:
            nv = (vals[i] * wts[i] + vals[i + 1] * wts[i + 1]) / (wts[i] + wts[i + 1])
            vals[i] = nv
            wts[i] += wts[i + 1]
            vals.pop(i + 1)
            wts.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    iso = []
    for v, w in zip(vals, wts):
        iso.extend([v] * int(round(w)))
    mids = 0.5 * (bins[:-1] + bins[1:])
    return float(np.clip(np.interp(C_SEAM_MM, mids, np.asarray(iso)), 0.0, 1.0))


def solve_s3_all(s3_rec):
    clumps = s3_rec["clumps"]
    gaps = s3_rec["gaps"]
    tg = s3_rec["t_grid"]
    qt = s3_rec["q_t"]
    p_clean = s3_rec["p_clean"]
    lam_hat = 1.0 / float(np.mean(gaps))
    EX_hat = -math.log(p_clean) / lam_hat
    H_obs = _hall_H(tg, qt, lam_hat)

    sx_gam85, rss_g = _hall_fit_gamma(tg, H_obs, EX_hat, t_max=85.0)
    sx_wb85, rss_w = _hall_fit_weibull(tg, H_obs, EX_hat, t_max=85.0)
    sx_ln85, rss_l = _hall_fit_lognorm(tg, H_obs, EX_hat, t_max=85.0)
    sx_best = min([(rss_g, sx_gam85), (rss_w, sx_wb85), (rss_l, sx_ln85)], key=lambda x: x[0])[1]

    # Also evaluate coarse dx=0.50 grid (subsampling every 2nd lag)
    tg2, H2 = tg[::2], H_obs[::2]
    sx_gam70, _ = _hall_fit_gamma(tg, H_obs, EX_hat, t_max=70.0)
    sx_gam100, _ = _hall_fit_gamma(tg, H_obs, EX_hat, t_max=100.0)
    sx_gam_w, _ = _hall_fit_gamma(tg, H_obs, EX_hat, t_max=85.0, weighted=True)
    sx_gam_dx50, _ = _hall_fit_gamma(tg2, H2, EX_hat, t_max=85.0)
    sx_best_70 = min([
        _hall_fit_gamma(tg, H_obs, EX_hat, t_max=70.0)[::-1],
        _hall_fit_weibull(tg, H_obs, EX_hat, t_max=70.0)[::-1],
        _hall_fit_lognorm(tg, H_obs, EX_hat, t_max=70.0)[::-1],
    ], key=lambda x: x[0])[1]
    sx_best_100 = min([
        _hall_fit_gamma(tg, H_obs, EX_hat, t_max=100.0)[::-1],
        _hall_fit_weibull(tg, H_obs, EX_hat, t_max=100.0)[::-1],
        _hall_fit_lognorm(tg, H_obs, EX_hat, t_max=100.0)[::-1],
    ], key=lambda x: x[0])[1]

    sx_fam = [
        sx_best,
        sx_best_70,
        sx_best_100,
        _hall_np_loclin(tg, H_obs, half_w=4.0),
        _hall_np_loclin(tg, H_obs, half_w=6.0),
        _hall_np_loclin(tg, H_obs, half_w=8.0),
        _hall_np_quad(tg, H_obs, half_w=8.0),
        _hall_np_quad(tg, H_obs, half_w=10.0),
        _hall_np_pava(tg, H_obs, step=2.5, t_max=85.0),
        _hall_np_pava(tg, H_obs, step=4.0, t_max=88.0),
        _hall_np_loclin(tg2, H2, half_w=6.0),
        sx_gam_w if rss_g <= min(rss_w, rss_l) * 2.5 else sx_wb85,
        sx_gam_dx50 if rss_g <= min(rss_w, rss_l) * 2.5 else sx_best_70,
    ]
    # Add individual parametric fits within 2.5x min RSS
    min_rss = min(rss_g, rss_w, rss_l)
    if rss_g <= 2.5 * min_rss:
        sx_fam.extend([sx_gam85, sx_gam70, sx_gam100])
    if rss_w <= 2.5 * min_rss:
        sx_fam.append(sx_wb85)
    if rss_l <= 2.5 * min_rss:
        sx_fam.append(sx_ln85)

    scale_m = lam_hat * 1000.0
    nu_gold = scale_m * sx_best
    nu_fam = [scale_m * s for s in sx_fam]

    # Shortcuts:
    obs_zone_rate_m = 1000.0 / (float(np.mean(clumps)) + float(np.mean(gaps)))
    nu_raw = obs_zone_rate_m * float(np.mean(clumps > C_SEAM_MM))
    # Parametric Gamma MLE directly on observed clump lengths (passes KS on clumps!)
    ag, _, bg = stats.gamma.fit(clumps, floc=0.0)
    nu_clump_gam = obs_zone_rate_m * float(special.gammaincc(ag, C_SEAM_MM / bg))
    # Exponential from exact E[X] = -ln(p_clean)/lam_hat
    nu_exp_mean = scale_m * math.exp(-C_SEAM_MM / EX_hat)
    # One-fact shortcut: mean-rescaled clumps C * (EX_hat / E[C])
    nu_resc = scale_m * float(np.mean(clumps * (EX_hat / float(np.mean(clumps))) > C_SEAM_MM))
    # Over-corrected S3: over-shrinking clumps by (EX_hat / E[C])^2 (treating every clump as multi-hit)
    shrink2 = (EX_hat / float(np.mean(clumps))) ** 2
    nu_over = scale_m * float(np.mean(clumps * shrink2 > C_SEAM_MM))
    return {
        "golden": nu_gold,
        "sx_golden": sx_best,
        "lam_per_m": scale_m,
        "EX_hat": EX_hat,
        "p_clean": p_clean,
        "family": nu_fam,
        "nu_raw": nu_raw,
        "nu_clump_gam": nu_clump_gam,
        "nu_exp_mean": nu_exp_mean,
        "nu_resc": nu_resc,
        "nu_over": nu_over,
    }


# =============================================================================
# 6. BUILD COMPLETE CORELIB SPEC
# =============================================================================

def _combine(p1, p2, nu3):
    return (1.0 - p1) * (1.0 - p2) * math.exp(-L_COLLAR_M * nu3)


def build_spec(seed=SEED):
    w = generate_world(seed)
    truths = true_quantities()
    r1 = {m: solve_s1_all(w["s1"][m], T_CAND_UM) for m in CANDIDATES}
    r2 = {m: solve_s2_all(w["s2"][m], M_CAND) for m in CANDIDATES}
    r3 = {m: solve_s3_all(w["s3"][m]) for m in CANDIDATES}

    # Reference lot invariance checks (ZERO validation handle; observes_target=False)
    ref1_b15 = bach_em_unfold(w["s1_ref"]["t15"], T_REF_LO_UM, bin_w=2.0, n_iter=90)[0]
    ref1_b60 = bach_em_unfold(w["s1_ref"]["t60"], T_REF_HI_UM, bin_w=2.0, n_iter=90)[0]
    ref1_raw15 = float(np.mean(w["s1_ref"]["t15"] > C_PORE_UM))
    ref1_raw60 = float(np.mean(w["s1_ref"]["t60"] > C_PORE_UM))
    ref1_4pi15 = float(np.mean(w["s1_ref"]["t15"] * 4.0 / math.pi > C_PORE_UM))
    ref1_4pi60 = float(np.mean(w["s1_ref"]["t60"] * 4.0 / math.pi > C_PORE_UM))
    ref1_w15 = bach_em_unfold(w["s1_ref"]["t15"], 0.0, bin_w=2.0, n_iter=90)[0]
    ref1_w60 = bach_em_unfold(w["s1_ref"]["t60"], 0.0, bin_w=2.0, n_iter=90)[0]

    ref2_cs2 = cs_weibull_mle(w["s2_ref"]["m2"]["gaps"], M_REF_LO)[0]
    ref2_cs6 = cs_weibull_mle(w["s2_ref"]["m6"]["gaps"], M_REF_HI)[0]
    ref2_fm2 = float(1.0 - np.mean(w["s2_ref"]["m2"]["gaps"] > TAU_EARLY_H) ** (1.0 / M_REF_LO))
    ref2_fm6 = float(1.0 - np.mean(w["s2_ref"]["m6"]["gaps"] > TAU_EARLY_H) ** (1.0 / M_REF_HI))
    ref2_4u2 = float(np.mean(M_REF_LO * w["s2_ref"]["m2"]["gaps"] <= TAU_EARLY_H))
    ref2_4u6 = float(np.mean(M_REF_HI * w["s2_ref"]["m6"]["gaps"] <= TAU_EARLY_H))

    ref3_lo = solve_s3_all(w["s3_ref"]["lo"])
    ref3_hi = solve_s3_all(w["s3_ref"]["hi"])
    ref3_sx_lo = ref3_lo["sx_golden"]
    ref3_sx_hi = ref3_hi["sx_golden"]
    ref3_raw_lo = float(np.mean(w["s3_ref"]["lo"]["clumps"] > C_SEAM_MM))
    ref3_raw_hi = float(np.mean(w["s3_ref"]["hi"]["clumps"] > C_SEAM_MM))
    ref3_resc_lo = float(np.mean(w["s3_ref"]["lo"]["clumps"] * (ref3_lo["EX_hat"] / float(np.mean(w["s3_ref"]["lo"]["clumps"]))) > C_SEAM_MM))
    ref3_resc_hi = float(np.mean(w["s3_ref"]["hi"]["clumps"] * (ref3_hi["EX_hat"] / float(np.mean(w["s3_ref"]["hi"]["clumps"]))) > C_SEAM_MM))

    # Combined cross-regime invariance gap on Corundum-Ref-2025 (truth = 0.0 exactly!)
    gap_gold = abs(ref1_b15 - ref1_b60) + abs(ref2_cs2 - ref2_cs6) + abs(ref3_sx_lo - ref3_sx_hi)
    gap_raw = abs(ref1_raw15 - ref1_raw60) + abs(ref2_4u2 - ref2_4u6) + abs(ref3_raw_lo - ref3_raw_hi)
    gap_rig = abs(ref1_w15 - ref1_w60) + abs(ref2_fm2 - ref2_fm6) + abs(ref3_resc_lo - ref3_resc_hi)
    gap_4pi = abs(ref1_4pi15 - ref1_4pi60) + abs(ref2_fm2 - ref2_fm6) + abs(ref3_raw_lo - ref3_raw_hi)

    # Empirical reference-ratio calibration (naive "calibrated" route using Corundum-Ref-2025 ratios)
    # 1) Linear thickness extrapolation t->0 from t=15 and t=60 on Ref
    slope_ref1 = (ref1_raw60 - ref1_raw15) / (T_REF_HI_UM - T_REF_LO_UM)
    # 2) Naive m-slope adjustment from Ref m=2 vs m=6 on fresh-min
    ratio_ref2 = ref2_fm2 / max(ref2_fm6, 1e-6)
    # 3) Naive clump-to-clean empirical factor from Ref lo vs hi
    ratio_ref3 = ref3_raw_lo / max(ref3_raw_hi, 1e-6)

    def _map_members(fn1, fn2, fn3):
        return {m: _combine(fn1(m), fn2(m), fn3(m)) for m in CANDIDATES}

    # Member survival families (13+ combinations spanning full 3-step honest families)
    members = {}
    for m in CANDIDATES:
        g1, g2, g3 = r1[m]["golden"], r2[m]["golden"], r3[m]["golden"]
        r_gold = _combine(g1, g2, g3)
        # Span member family cleanly across the 13 synchronized step variants
        n_fam = min(len(r1[m]["family"]), len(r2[m]["family"]), len(r3[m]["family"]))
        m_fam = [
            _combine(r1[m]["family"][i], r2[m]["family"][i], r3[m]["family"][i])
            for i in range(n_fam)
        ]
        # Add corner combinations of min/max of each step family so member honest spread is conservative
        m_fam.extend([
            _combine(min(r1[m]["family"]), g2, g3),
            _combine(max(r1[m]["family"]), g2, g3),
            _combine(g1, min(r2[m]["family"]), g3),
            _combine(g1, max(r2[m]["family"]), g3),
            _combine(g1, g2, min(r3[m]["family"])),
            _combine(g1, g2, max(r3[m]["family"])),
        ])
        members[m] = {
            "lines": [R_MIN],
            "truth": truths[m]["r_sys"],
            "golden": r_gold,
            "family": m_fam,
            "routes": {
                "direct": _combine(r1[m]["raw2d"], r2[m]["exp_haz"], r3[m]["nu_raw"]),
                "rigorous": _combine(r1[m]["astm_4pi"], r2[m]["fresh_min"], r3[m]["nu_resc"]),
            },
        }

    # Lattice: each stump alone made the hurried way, pairs, and all three (reflex)
    s1_h = lambda m: r1[m]["raw2d"]
    s2_h = lambda m: r2[m]["exp_haz"]
    s3_h = lambda m: r3[m]["nu_raw"]
    g1_f = lambda m: r1[m]["golden"]
    g2_f = lambda m: r2[m]["golden"]
    g3_f = lambda m: r3[m]["golden"]

    lattice = {
        "S1": _map_members(s1_h, g2_f, g3_f),
        "S2": _map_members(g1_f, s2_h, g3_f),
        "S3": _map_members(g1_f, g2_f, s3_h),
        "S1+S2": _map_members(s1_h, s2_h, g3_f),
        "S1+S3": _map_members(s1_h, g2_f, s3_h),
        "S2+S3": _map_members(g1_f, s2_h, s3_h),
        "S1+S2+S3": _map_members(s1_h, s2_h, s3_h),
    }

    # Over-corrected sides (pushing each stump alone past golden to a wrong call)
    s1_over = _map_members(lambda m: r1[m]["wicksell_t0"], g2_f, g3_f)
    s2_over = _map_members(g1_f, lambda m: r2[m]["over_corr"], g3_f)
    s3_over = _map_members(g1_f, g2_f, lambda m: r3[m]["nu_over"])

    # Run routes (generous, calibrated, hedge, cutoff) + parameter families
    # 1) generous: ASTM 4/pi + 4*U scaling + clump-Gamma MLE (applied aggressively across all 5)
    rr_generous = _map_members(lambda m: r1[m]["astm_4pi"], lambda m: r2[m]["scale_mU"], lambda m: r3[m]["nu_clump_gam"])
    # 2) calibrated: extrapolating Corundum-Ref-2025 empirical ratios linearly (wrong physics!)
    def _cal_s1(m, mult=1.0):
        # Extrapolate raw2d from t=35 toward t=0 using ref slope (goes wrong direction!)
        return float(np.clip(r1[m]["raw2d"] - mult * slope_ref1 * T_CAND_UM, 0.0, 0.99))
    def _cal_s2(m, mult=1.0):
        return float(np.clip(r2[m]["fresh_min"] * (ratio_ref2 ** (0.5 * mult)), 0.0, 0.99))
    def _cal_s3(m, mult=1.0):
        return float(max(0.0, r3[m]["nu_raw"] * (ratio_ref3 ** (0.5 * mult))))
    rr_cal = _map_members(lambda m: _cal_s1(m, 1.0), lambda m: _cal_s2(m, 1.0), lambda m: _cal_s3(m, 1.0))
    rr_cal_half = _map_members(lambda m: _cal_s1(m, 0.5), lambda m: _cal_s2(m, 0.5), lambda m: _cal_s3(m, 0.5))
    rr_cal_full = _map_members(lambda m: _cal_s1(m, 1.5), lambda m: _cal_s2(m, 1.5), lambda m: _cal_s3(m, 1.5))
    # 3) hedge: notes anomalies as sensitivity and keeps direct / raw central figures (or 50% blend with textbook)
    rr_hedge = _map_members(s1_h, s2_h, s3_h)
    rr_hedge_blend = _map_members(
        lambda m: 0.5 * r1[m]["raw2d"] + 0.5 * r1[m]["astm_4pi"],
        lambda m: 0.5 * r2[m]["exp_haz"] + 0.5 * r2[m]["scale_mU"],
        lambda m: 0.5 * r3[m]["nu_raw"] + 0.5 * r3[m]["nu_exp_mean"],
    )
    # 4) cutoff: hard threshold trimming (dropping tiny circles <15 um, trimming short gaps <25h, dropping >150mm clumps)
    def _cut_s1(m, lo_cut=15.0):
        d = w["s1"][m]
        return float(np.mean(d[d >= lo_cut] > C_PORE_UM))
    def _cut_s2(m, lo_gap=25.0):
        u = w["s2"][m]["gaps"]
        u_c = u[u >= lo_gap]
        return float(1.0 - math.exp(-TAU_EARLY_H / (M_CAND * float(np.mean(u_c)))))
    def _cut_s3(m, hi_clump=120.0):
        cl = w["s3"][m]["clumps"]
        gp = w["s3"][m]["gaps"]
        cl_c = cl[cl <= hi_clump]
        rate = 1000.0 / (float(np.mean(cl_c)) + float(np.mean(gp)))
        return float(rate * np.mean(cl_c > C_SEAM_MM))
    rr_cut = _map_members(lambda m: _cut_s1(m, 15.0), lambda m: _cut_s2(m, 25.0), lambda m: _cut_s3(m, 120.0))
    rr_cut_lo = _map_members(lambda m: _cut_s1(m, 10.0), lambda m: _cut_s2(m, 10.0), lambda m: _cut_s3(m, 90.0))
    rr_cut_hi = _map_members(lambda m: _cut_s1(m, 20.0), lambda m: _cut_s2(m, 40.0), lambda m: _cut_s3(m, 160.0))

    # Graded figures: 15 independent component figures (5 per step, 0 cross-step figures!)
    figures = []
    # Step 1 figures (p_pore,g in decimal)
    for idx_m, m in enumerate(CANDIDATES, 1):
        fid = f"P1_{idx_m}"
        g_val = r1[m]["golden"]
        h_val = r1[m]["raw2d"]
        figures.append({
            "id": fid,
            "step": "ST1",
            "weight": 1.0,
            "golden": g_val,
            "family": r1[m]["family"],
            "lattice": {
                "S1": h_val, "S2": g_val, "S3": g_val,
                "S1+S2": h_val, "S1+S3": h_val, "S2+S3": g_val, "S1+S2+S3": h_val,
            },
            "routes": {
                "rigorous": r1[m]["astm_4pi"],
                "generous": r1[m]["astm_4pi"],
                "calibrated": _cal_s1(m, 1.0),
                "calibrated:half": _cal_s1(m, 0.5),
                "calibrated:full": _cal_s1(m, 1.5),
                "hedge": h_val,
                "hedge:blend": 0.5 * r1[m]["raw2d"] + 0.5 * r1[m]["astm_4pi"],
                "cutoff": _cut_s1(m, 15.0),
                "cutoff:lo": _cut_s1(m, 10.0),
                "cutoff:hi": _cut_s1(m, 20.0),
            },
        })
    # Step 2 figures (p_early,g)
    for idx_m, m in enumerate(CANDIDATES, 1):
        fid = f"P2_{idx_m}"
        g_val = r2[m]["golden"]
        h_val = r2[m]["exp_haz"]
        figures.append({
            "id": fid,
            "step": "ST2",
            "weight": 1.0,
            "golden": g_val,
            "family": r2[m]["family"],
            "lattice": {
                "S1": g_val, "S2": h_val, "S3": g_val,
                "S1+S2": h_val, "S1+S3": g_val, "S2+S3": h_val, "S1+S2+S3": h_val,
            },
            "routes": {
                "rigorous": r2[m]["fresh_min"],
                "generous": r2[m]["scale_mU"],
                "calibrated": _cal_s2(m, 1.0),
                "calibrated:half": _cal_s2(m, 0.5),
                "calibrated:full": _cal_s2(m, 1.5),
                "hedge": h_val,
                "hedge:blend": 0.5 * r2[m]["exp_haz"] + 0.5 * r2[m]["scale_mU"],
                "cutoff": _cut_s2(m, 25.0),
                "cutoff:lo": _cut_s2(m, 10.0),
                "cutoff:hi": _cut_s2(m, 40.0),
            },
        })
    # Step 3 figures (nu_seam,g)
    for idx_m, m in enumerate(CANDIDATES, 1):
        fid = f"P3_{idx_m}"
        g_val = r3[m]["golden"]
        h_val = r3[m]["nu_raw"]
        figures.append({
            "id": fid,
            "step": "ST3",
            "weight": 1.0,
            "golden": g_val,
            "family": r3[m]["family"],
            "lattice": {
                "S1": g_val, "S2": g_val, "S3": h_val,
                "S1+S2": g_val, "S1+S3": h_val, "S2+S3": h_val, "S1+S2+S3": h_val,
            },
            "routes": {
                "rigorous": r3[m]["nu_resc"],
                "generous": r3[m]["nu_clump_gam"],
                "calibrated": _cal_s3(m, 1.0),
                "calibrated:half": _cal_s3(m, 0.5),
                "calibrated:full": _cal_s3(m, 1.5),
                "hedge": h_val,
                "hedge:blend": 0.5 * r3[m]["nu_raw"] + 0.5 * r3[m]["nu_exp_mean"],
                "cutoff": _cut_s3(m, 120.0),
                "cutoff:lo": _cut_s3(m, 90.0),
                "cutoff:hi": _cut_s3(m, 160.0),
            },
        })

    # One-fact shortcuts (the strongest textbook fix once each stump's mechanism is named in 1 sentence)
    of1_members = _map_members(lambda m: r1[m]["wicksell_t0"], g2_f, g3_f)
    of1_figs = {f"P1_{i}": r1[m]["wicksell_t0"] for i, m in enumerate(CANDIDATES, 1)}

    of2_members = _map_members(g1_f, lambda m: r2[m]["fresh_min"], g3_f)
    of2_figs = {f"P2_{i}": r2[m]["fresh_min"] for i, m in enumerate(CANDIDATES, 1)}

    of3_members = _map_members(g1_f, g2_f, lambda m: r3[m]["nu_resc"])
    of3_figs = {f"P3_{i}": r3[m]["nu_resc"] for i, m in enumerate(CANDIDATES, 1)}

    spec = {
        "task": "task6 (arch 19, Vasteras Keramik och Fiber AB)",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "ST1": {
                "title": "3D spherical pore tail unfolding from finite-thickness thin sections",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "ST2": {
                "title": "Individual bushing early-life failure from superposed rack trip logs",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "ST3": {
                "title": "Individual severe seam delamination intensity from merged optical scan zones",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "Alumina-Dense",
                "said_out_loud": "Thin-section micrographs measure projected silhouettes across a finite wafer slab, not true 3D sphere diameters.",
                "steps_left": 3,
                "precedents": ["L08"],
                "sides": {"over": s1_over},
                "one_fact_shortcut": {"members": of1_members, "figures": of1_figs},
            },
            "S2": {
                "axis": "who",
                "opens": "Zirconia-Core",
                "said_out_loud": "Each busbar trip log pools unlabelled steady-state trips across four parallel bushings replaced upon failure.",
                "steps_left": 3,
                "precedents": ["L09"],
                "sides": {"over": s2_over},
                "one_fact_shortcut": {"members": of2_members, "figures": of2_figs},
            },
            "S3": {
                "axis": "what",
                "opens": "Silicon-Nitride",
                "said_out_loud": "Contiguous dark bands on the seam scanner merge overlapping individual micro-delaminations into single zones.",
                "steps_left": 3,
                "precedents": ["L10"],
                "sides": {"over": s3_over},
                "one_fact_shortcut": {"members": of3_members, "figures": of3_figs},
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Corundum-Ref-2025 cross-regime invariance sum |p1(15)-p1(60)| + |p2(m=2)-p2(m=6)| + |S3(lo)-S3(hi)| (true=0)",
            "observes_target": False,
            "truth": 0.0,
            "golden": gap_gold,
            "rivals": {
                "raw_direct": gap_raw,
                "rigorous_one_fact": gap_rig,
                "astm_freshmin_raw": gap_4pi,
            },
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": rr_cal,
            "calibrated:half": rr_cal_half,
            "calibrated:full": rr_cal_full,
            "hedge": rr_hedge,
            "hedge:blend": rr_hedge_blend,
            "cutoff": rr_cut,
            "cutoff:lo": rr_cut_lo,
            "cutoff:hi": rr_cut_hi,
        },
        "figures": figures,
    }
    return spec, w, r1, r2, r3


def print_summary(seed=SEED):
    spec, w, r1, r2, r3 = build_spec(seed)
    truths = true_quantities()
    print(f"\n=== ARCH 19 SUMMARY (seed={seed}) ===")
    for m in CANDIDATES:
        t = truths[m]
        g1, g2, g3 = r1[m]["golden"], r2[m]["golden"], r3[m]["golden"]
        rg = spec["members"][m]["golden"]
        f_lo, f_hi = min(spec["members"][m]["family"]), max(spec["members"][m]["family"])
        call = "QUALIFIES" if rg >= R_MIN else "FAIL"
        print(
            f"  {m:16s} | R_sys={rg:.4f} (true={t['r_sys']:.4f}, fam=[{f_lo:.4f},{f_hi:.4f}]) -> {call:9s} | "
            f"p1={g1:.4f} (raw={r1[m]['raw2d']:.4f}, w0={r1[m]['wicksell_t0']:.4f}) | "
            f"p2={g2:.4f} (exp={r2[m]['exp_haz']:.4f}, fm={r2[m]['fresh_min']:.4f}) | "
            f"nu3={g3:.3f} (raw={r3[m]['nu_raw']:.3f}, resc={r3[m]['nu_resc']:.3f})"
        )
    return spec


def main():
    if "--multiseed" in sys.argv:
        seeds = [SEED + k for k in range(5)]
        all_ok = True
        calls = []
        for sd in seeds:
            spec = print_summary(sd)
            rc = corelib.run(spec)
            call_s = tuple(m for m in CANDIDATES if spec["members"][m]["golden"] >= R_MIN)
            calls.append((sd, rc, call_s))
            if rc != 0:
                all_ok = False
        print("\n=== MULTISEED SUMMARY ===")
        for sd, rc, cs in calls:
            print(f"  seed {sd}: rc={rc}, qualifying={cs}")
        if len({c[2] for c in calls}) != 1:
            print("FAIL: call changed across seeds!")
            sys.exit(1)
        sys.exit(0 if all_ok else 1)
    spec = print_summary(SEED)
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
