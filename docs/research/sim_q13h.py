#!/usr/bin/env python3
"""Run C round 3, Q13h: worked calculation (not a source).

Simulates recall@5 for two systems answering the same questions, then measures
(1) the Type I error of four paired tests under the null, and (2)-(3) the
coverage of three 95% intervals for one system's mean and for the paired mean
difference under a 0.10 alternative shift.

Usage:  python -B docs/research/sim_q13h.py
Only randomness: numpy.random.Generator(numpy.random.PCG64(20261210)).
Exit code 1 (and no stdout) if a self-check fails.
"""

import collections
import csv
import math
import os
import sys
import time

import numpy as np
from scipy import stats

SEED = 20261210
CSV_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "stress", "stress_slice.csv"
)
EXPECTED_COUNTS = {1: 88, 2: 54, 3: 35, 4: 43, 5: 22, 6: 15, 7: 12, 8: 14, 9: 12, 10: 5}
N_ROWS = 300
K = 5  # recall@K
LCM = 2520  # lcm(1..10); hits / |E| is an integer multiple of 1/2520, so lattice sums are exact
SCENARIOS = [("U", 0.5, 0.5), ("M", 2.0, 2.0), ("EASY", 4.0, 1.0), ("HARD", 1.0, 4.0)]
NS = (44, 59)
R = 2000  # replications per cell
B = 1999  # bootstrap resamples (percentile and BCa share them) and bootstrap-shift resamples
M_SIGN = 1999  # sign-flip randomisations
ALPHA = 0.05
TOL = 1e-12
SHIFT = 0.10  # Part 3 alternative: p_B = min(1, p_q + SHIFT)
TRUTH_DRAWS = 1_000_000
SANITY_N = 44
COVER_TARGET = 0.93
Z_LO = float(stats.norm.ppf(0.025))
Z_HI = float(stats.norm.ppf(0.975))


def load_size_distribution():
    sizes = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ids = [t for t in row["expected_listing_ids"].split(";") if t.strip()]
            sizes.append(len(ids))
    counts = collections.Counter(sizes)
    observed = {k: counts[k] for k in sorted(counts)}
    ok = len(sizes) == N_ROWS and observed == EXPECTED_COUNTS
    sizes_arr = np.array(sorted(observed), dtype=np.int64)
    probs = np.array([observed[k] for k in sizes_arr.tolist()], dtype=float) / len(sizes)
    return ok, len(sizes), observed, sizes_arr, probs


def draw_hits(rng, reps, n, a, b, shift, sizes, probs):
    """Return lattice scores XA, XB (int64, units of 1/LCM) and |E| for reps x n questions."""
    E = rng.choice(sizes, size=(reps, n), p=probs)
    c = np.minimum(K, E)
    pq = rng.beta(a, b, size=(reps, n))
    hA = rng.binomial(c, pq)
    hB = rng.binomial(c, np.minimum(1.0, pq + shift))
    scale = LCM // E
    return hA * scale, hB * scale, E


def rate(p):
    r = float(np.mean(p < ALPHA))
    return r, math.sqrt(r * (1.0 - r) / len(p))


def paired_tests(D, rng):
    """D: (reps, n) paired differences d = rB - rA. Returns p-value arrays and counters."""
    reps, n = D.shape
    p = {k: np.empty(reps) for k in ("t", "sign", "boot", "wilcoxon")}
    zero_reps = 0
    wilcox_valueerror = 0
    for i in range(reps):
        d = D[i]
        dbar = float(d.mean())
        all_zero = not np.any(d)
        if all_zero:
            zero_reps += 1
            p["t"][i] = 1.0
            p["wilcoxon"][i] = 1.0
        else:
            p["t"][i] = stats.ttest_1samp(d, 0.0).pvalue
            try:
                p["wilcoxon"][i] = stats.wilcoxon(d, zero_method="wilcox", correction=False).pvalue
            except ValueError:
                wilcox_valueerror += 1
                p["wilcoxon"][i] = 1.0
        # sign-flip randomisation (exact for n questions up to Monte Carlo over M_SIGN signs)
        S = rng.integers(0, 2, size=(M_SIGN, n)) * 2.0 - 1.0
        stat = np.abs(S @ d) / n
        p["sign"][i] = (np.count_nonzero(stat >= abs(dbar) - TOL) + 1) / (M_SIGN + 1)
        # bootstrap-shift (Urbano, Lima and Hanjalic 2019)
        cen = d - dbar
        idx = rng.integers(0, n, size=(B, n))
        bstat = np.abs(cen[idx].mean(axis=1))
        p["boot"][i] = (np.count_nonzero(bstat >= abs(dbar) - TOL) + 1) / (B + 1)
    return p, zero_reps, wilcox_valueerror


def bca_interval(x, bsum, S, n):
    """BCa interval for the mean of lattice values x (length n).

    bsum: lattice sums of the B bootstrap resamples; S: sum(x). Comparisons with
    theta_hat are exact on the integer lattice. Returns (lo, hi, category); category
    is None when the interval is defined.
    """
    less = int(np.count_nonzero(bsum < S))
    eq = int(np.count_nonzero(bsum == S))
    prop = (less + 0.5 * eq) / B
    if prop <= 0.0 or prop >= 1.0:
        return None, None, "z0 infinite"
    z0 = float(stats.norm.ppf(prop))
    e = x - S / n  # proportional to (m - theta_(i)); the factor (n-1) cancels in a
    ss = float(np.sum(e * e))
    if ss == 0.0:
        return None, None, "a undefined (zero denominator)"
    acc = float(np.sum(e**3)) / (6.0 * ss**1.5)
    den_lo = 1.0 - acc * (z0 + Z_LO)
    den_hi = 1.0 - acc * (z0 + Z_HI)
    if abs(den_lo) < 1e-12 or abs(den_hi) < 1e-12:
        return None, None, "1 - a(z0+z) = 0"
    a1 = float(stats.norm.cdf(z0 + (z0 + Z_LO) / den_lo))
    a2 = float(stats.norm.cdf(z0 + (z0 + Z_HI) / den_hi))
    if a1 > a2:
        return None, None, "alpha1 > alpha2"
    bm = bsum / (n * LCM)
    lo, hi = np.quantile(bm, [a1, a2])
    return float(lo), float(hi), None


def interval_block(X, rng):
    """Three 95% intervals for the mean of each row of lattice matrix X (reps, n)."""
    reps, n = X.shape
    t_crit = float(stats.t.ppf(0.975, n - 1))
    lo = {m: np.full(reps, np.nan) for m in ("pct", "bca", "t")}
    hi = {m: np.full(reps, np.nan) for m in ("pct", "bca", "t")}
    cats = collections.Counter()
    for i in range(reps):
        x = X[i]
        S = int(x.sum())
        idx = rng.integers(0, n, size=(B, n))  # one set of B resamples shared by pct and BCa
        bsum = x[idx].sum(axis=1)
        bm = bsum / (n * LCM)
        lo["pct"][i], hi["pct"][i] = np.quantile(bm, [0.025, 0.975])
        bl, bh, cat = bca_interval(x, bsum, S, n)
        if cat is None:
            lo["bca"][i], hi["bca"][i] = bl, bh
        else:
            cats[cat] += 1
        mean = S / (n * LCM)
        sd = float(x.astype(float).std(ddof=1)) / LCM
        half = 0.0 if sd == 0.0 else t_crit * sd / math.sqrt(n)
        lo["t"][i], hi["t"][i] = mean - half, mean + half
    return lo, hi, cats


def coverage_summary(lo, hi, mu):
    reps = len(lo["t"])
    deg = np.isnan(lo["bca"])
    out = {}
    labels = {"pct": "percentile bootstrap", "bca": "BCa bootstrap", "t": "Student t"}
    for m in ("pct", "bca", "t"):
        lower, upper = lo[m], hi[m]
        covered = (lower <= mu) & (mu <= upper)
        cov = float(covered.mean())
        ok = ~np.isnan(lower)
        out[m] = {
            "label": labels[m],
            "cov": cov,
            "se": math.sqrt(cov * (1.0 - cov) / reps),
            "width": float(np.mean(upper[ok] - lower[ok])),
            "n_ok": int(ok.sum()),
            "deg": int(deg.sum()) if m == "bca" else 0,
            "cov_nondeg": float(covered[~deg].mean()) if m == "bca" else None,
        }
    return out


def fmt_rate(r, se):
    return f"{r:.4f} +/- {se:.4f}"


def main():
    t_start = time.perf_counter()
    rng = np.random.Generator(np.random.PCG64(SEED))
    times = {}
    failures = []

    ok_counts, n_rows, observed, sizes, probs = load_size_distribution()
    if not ok_counts:
        failures.append(f"(i) size counts {observed} (rows {n_rows}) differ from {EXPECTED_COUNTS}")

    # (ii) sanity cell: Normal(0,1) paired differences, n = 44
    t0 = time.perf_counter()
    Zs = rng.normal(0.0, 1.0, size=(R, SANITY_N))
    ps_s, _, _ = paired_tests(Zs, rng)
    sanity = {k: rate(ps_s[k]) for k in ps_s}
    sanity_ok = all(abs(sanity[k][0] - 0.05) <= 0.015 for k in ("t", "sign"))
    if not sanity_ok:
        failures.append(
            f"(ii) sanity t={sanity['t'][0]:.4f} sign={sanity['sign'][0]:.4f} outside 0.05 +/- "
            "0.015"
        )
    times["sanity"] = time.perf_counter() - t0

    # Truth: single-question draws, 1,000,000 per scenario (shared by n = 44 and 59)
    t0 = time.perf_counter()
    truths = {}
    for name, a, b in SCENARIOS:
        XA, XB, E = draw_hits(rng, 1, TRUTH_DRAWS, a, b, SHIFT, sizes, probs)
        rA = XA[0] / LCM
        dd = (XB[0] - XA[0]) / LCM
        truths[name] = {
            "mu": float(rA.mean()),
            "mu_se": float(rA.std(ddof=1) / math.sqrt(TRUTH_DRAWS)),
            "delta": float(dd.mean()),
            "delta_se": float(dd.std(ddof=1) / math.sqrt(TRUTH_DRAWS)),
            "mean_E": float(E[0].mean()),
            "ceiling_share": float(np.mean(E[0] > K)),
        }
    times["truth"] = time.perf_counter() - t0

    # Part 1: Type I error under the null (p_A = p_B = p_q)
    t0 = time.perf_counter()
    part1 = {}
    for name, a, b in SCENARIOS:
        for n in NS:
            XA, XB, _ = draw_hits(rng, R, n, a, b, 0.0, sizes, probs)
            D = (XB - XA) / LCM
            ps, zero_reps, wv = paired_tests(D, rng)
            part1[(name, n)] = {
                "rates": {k: rate(ps[k]) for k in ps},
                "nan": {k: int(np.isnan(ps[k]).sum()) for k in ps},
                "zero_share": zero_reps / R,
                "wv": wv,
            }
    times["part1"] = time.perf_counter() - t0

    # Part 2: coverage of system A's mean (p_A = p_q)
    t0 = time.perf_counter()
    part2 = {}
    for name, a, b in SCENARIOS:
        for n in NS:
            XA, _, _ = draw_hits(rng, R, n, a, b, 0.0, sizes, probs)
            lo, hi, cats = interval_block(XA, rng)
            part2[(name, n)] = {"cov": coverage_summary(lo, hi, truths[name]["mu"]), "cats": cats}
    times["part2"] = time.perf_counter() - t0

    # Part 3: coverage of the paired mean difference (p_B = min(1, p_q + SHIFT))
    t0 = time.perf_counter()
    part3 = {}
    for name, a, b in SCENARIOS:
        for n in NS:
            XA, XB, _ = draw_hits(rng, R, n, a, b, SHIFT, sizes, probs)
            lo, hi, cats = interval_block(XB - XA, rng)
            part3[(name, n)] = {
                "cov": coverage_summary(lo, hi, truths[name]["delta"]),
                "cats": cats,
            }
    times["part3"] = time.perf_counter() - t0

    if failures:
        sys.stderr.write("SELF-CHECK FAILED; no report written:\n" + "\n".join(failures) + "\n")
        sys.exit(1)

    cells = [(name, n) for name, _, _ in SCENARIOS for n in NS]
    L = []
    add = L.append

    add("# Run C round 3, Q13h: worked simulation of paired-test error and interval coverage")
    add("")
    add("- **Run name:** Run C round 3, Q13h")
    add("- **Date:** 10 December 2026")
    add("- **Label:** worked calculation (not a source)")
    add(
        "- **Assumptions:** questions are i.i.d. draws from a model in which |E| follows the "
        "expected-set size distribution of data/stress/stress_slice.csv (300 rows); c = min(5, "
        "|E|); "
        "question difficulty p_q ~ Beta(a, b); each system's hits ~ Binomial(c, p) independently "
        "given "
        "p_q; recall@5 = hits / |E|. Null: p_A = p_B = p_q. Alternative (Part 3): p_B = min(1, p_q "
        "+ 0.10). "
        "Scenarios U (0.5, 0.5), M (2, 2), EASY (4, 1), HARD (1, 4); n = 44 and 59. "
        "The data are generated, not observed, so the numbers describe this model only and are not "
        "a "
        "measurement of any retriever."
    )
    add(
        "- **Seed and randomness:** numpy.random.Generator(numpy.random.PCG64(20261210)) is the "
        "only "
        "random source; cells run in the order sanity, truth, Part 1, Part 2, Part 3."
    )
    add("- **Command:** `python -B docs/research/sim_q13h.py`")
    add(
        "- **Exactness notes:** recall values are kept on the integer lattice of 1/2520 (lcm of "
        "1..10), so "
        "the BCa comparisons with theta_hat are exact. The Part 1 comparisons use the brief's "
        "1e-12 tolerance, "
        "which gives the same outcome because distinct lattice means differ by at least 1/(2520 "
        "n). "
        "The BCa acceleration uses e = x - mean(x), which is proportional to the brief's jackknife "
        "deviations "
        "and gives the same a."
    )
    add(
        "- **Model ceiling:** recall@5 is at most min(5, |E|) / |E|, so it is 1 only for |E| <= 5 "
        "and "
        "at most 0.5 for |E| = 10. "
        "Truth share of questions with |E| > 5: "
        + ", ".join(f"{k}: {truths[k]['ceiling_share']:.3f}" for k, _, _ in SCENARIOS)
        + "."
    )
    add("")
    add("## Self-checks")
    add("")
    add(
        "- (i) Expected-set size counts from the stress slice: "
        + ", ".join(f"{k}:{v}" for k, v in observed.items())
        + f" (total {n_rows}). Matches the parent's counts: PASS."
    )
    add(
        f"- (ii) Sanity cell, Normal(0,1) differences, n = {SANITY_N}, R = {R}: "
        f"paired t {fmt_rate(*sanity['t'])}; sign-flip {fmt_rate(*sanity['sign'])}; "
        f"bootstrap-shift {fmt_rate(*sanity['boot'])}; Wilcoxon {fmt_rate(*sanity['wilcoxon'])}. "
        "t and sign-flip within 0.05 +/- 0.015: PASS."
    )
    add("")
    add("## Truth values (1,000,000 single-question draws per scenario)")
    add("")
    add(
        "| Scenario | mu (system A mean recall) | Delta (B minus A, B at p_q + 0.10) | mean |E| | "
        "share |E| > 5 |"
    )
    add("| --- | --- | --- | --- | --- |")
    for name, _, _ in SCENARIOS:
        t = truths[name]
        add(
            f"| {name} | {t['mu']:.5f} (SE {t['mu_se']:.5f}) | {t['delta']:.5f} (SE "
            f"{t['delta_se']:.5f}) "
            f"| {t['mean_E']:.3f} | {t['ceiling_share']:.3f} |"
        )
    add("")
    add(
        "## Part 1: Type I error at alpha = 0.05 (null; rejection rate +/- Monte Carlo SE, R = "
        "2000)"
    )
    add("")
    add(
        "| Scenario | n | paired t | sign-flip | bootstrap-shift | Wilcoxon | d all zero (share) | "
        "Wilcoxon ValueError | NaN p-values |"
    )
    add("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for c in cells:
        r = part1[c]
        nan_txt = "/".join(str(r["nan"][k]) for k in ("t", "sign", "boot", "wilcoxon"))
        add(
            f"| {c[0]} | {c[1]} | {fmt_rate(*r['rates']['t'])} | {fmt_rate(*r['rates']['sign'])} "
            f"| {fmt_rate(*r['rates']['boot'])} | {fmt_rate(*r['rates']['wilcoxon'])} "
            f"| {r['zero_share']:.4f} | {r['wv']} | {nan_txt} |"
        )
    add("")
    add("NaN counts are listed in the order t / sign / boot / Wilcoxon.")
    add("")

    def interval_table(title, part, truth_key):
        add(f"## {title}")
        add("")
        add(
            "| Scenario | n | Method | Coverage | MC SE | Mean width | Degenerate (counted as "
            "misses) | Coverage excluding degenerate |"
        )
        add("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for c in cells:
            cov = part[c]["cov"]
            for m in ("pct", "bca", "t"):
                s = cov[m]
                deg_txt = "-"
                ex_txt = "-"
                if m == "bca":
                    cat_txt = (
                        ", ".join(f"{k}: {v}" for k, v in sorted(part[c]["cats"].items())) or "none"
                    )
                    deg_txt = f"{s['deg']} ({cat_txt})"
                    ex_txt = f"{s['cov_nondeg']:.4f}"
                add(
                    f"| {c[0]} | {c[1]} | {s['label']} | {s['cov']:.4f} | {s['se']:.4f} "
                    f"| {s['width']:.4f} | {deg_txt} | {ex_txt} |"
                )
        add("")
        add(
            "Mean width is over non-degenerate replications for BCa and over all replications for "
            "the other two. "
            "Coverage counts a degenerate BCa replication as a miss; the excluding-degenerate "
            "column is shown for information."
        )
        add("")

    add("")
    interval_table(
        "Part 2: coverage of system A's mean recall (95% intervals, R = 2000, B = 1999)",
        part2,
        "mu",
    )
    interval_table(
        "Part 3: coverage of the paired mean difference, B minus A (95% intervals, R = 2000, B = "
        "1999)",
        part3,
        "delta",
    )

    # Pre-registered conditions: computed from unrounded rates
    cov2 = {c: {m: part2[c]["cov"][m]["cov"] for m in ("pct", "bca", "t")} for c in cells}
    cov3 = {c: {m: part3[c]["cov"][m]["cov"] for m in ("pct", "bca", "t")} for c in cells}
    t_r = [part1[c]["rates"]["t"][0] for c in cells]
    s_r = [part1[c]["rates"]["sign"][0] for c in cells]
    b_r = [part1[c]["rates"]["boot"][0] for c in cells]
    w_r = [part1[c]["rates"]["wilcoxon"][0] for c in cells]
    t3_cov = [cov3[c]["t"] for c in cells]

    cond1 = all(0.035 <= x <= 0.065 for x in t_r + s_r) and all(x >= COVER_TARGET for x in t3_cov)
    cond2 = any(x > 0.065 for x in b_r)
    cond3_p2 = any(
        cov2[c]["pct"] < COVER_TARGET and max(cov2[c]["bca"], cov2[c]["t"]) >= COVER_TARGET
        for c in cells
    )
    cond3_p3 = any(
        cov3[c]["pct"] < COVER_TARGET and max(cov3[c]["bca"], cov3[c]["t"]) >= COVER_TARGET
        for c in cells
    )
    cond4 = any(abs(x - 0.05) > 0.015 for x in w_r)

    add("## Ranges across the 8 cells (unrounded)")
    add("")
    add(f"- paired t rate: min {min(t_r):.4f}, max {max(t_r):.4f}")
    add(f"- sign-flip rate: min {min(s_r):.4f}, max {max(s_r):.4f}")
    add(f"- bootstrap-shift rate: min {min(b_r):.4f}, max {max(b_r):.4f}")
    add(f"- Wilcoxon rate: min {min(w_r):.4f}, max {max(w_r):.4f}")
    add(
        f"- Part 2 percentile coverage: min {min(cov2[c]['pct'] for c in cells):.4f}; BCa min "
        f"{min(cov2[c]['bca'] for c in cells):.4f}; t min {min(cov2[c]['t'] for c in cells):.4f}"
    )
    add(
        f"- Part 3 percentile coverage: min {min(cov3[c]['pct'] for c in cells):.4f}; BCa min "
        f"{min(cov3[c]['bca'] for c in cells):.4f}; t min {min(cov3[c]['t'] for c in cells):.4f}"
    )
    add("")
    add("## Which pre-registered conditions the numbers meet")
    add("")
    add(
        "- Condition 1 (paired t and randomisation within 0.035 to 0.065 in every cell, and the "
        "Part 3 t interval at least 0.93 in every cell): "
        f"{'MET' if cond1 else 'NOT MET'}."
    )
    add(
        f"- Condition 2 (bootstrap-shift above 0.065 in any cell): {'MET' if cond2 else 'NOT MET'}"
        f" (max {max(b_r):.4f})."
    )
    add(
        f"- Condition 3, Part 2 (percentile below 0.93 in a cell where BCa or t is at least 0.93): "
        f"{'MET' if cond3_p2 else 'NOT MET'}."
    )
    add(
        f"- Condition 3, Part 3: {'MET' if cond3_p3 else 'NOT MET'}. The brief does not say which "
        "part "
        "condition 3 covers, so both are reported."
    )
    add(
        "- Condition 4 (Wilcoxon more than 0.015 from 0.05 in any cell): "
        f"{'MET' if cond4 else 'NOT MET'}"
        f" (largest departure {max(abs(x - 0.05) for x in w_r):.4f})."
    )
    add("")
    add("## Self-check (iii): run time")
    add("")
    add("- " + "; ".join(f"{k}: {v:.1f} s" for k, v in times.items()))
    add(f"- total: {time.perf_counter() - t_start:.1f} s")
    add("")

    sys.stdout.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
