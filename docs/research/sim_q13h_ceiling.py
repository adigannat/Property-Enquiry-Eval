"""Run C round 3, Q13h addendum: near-ceiling cells and the beta-on-sum interval.

Worked calculation, not a source. Written by the parent session to cover what the round-3
simulation (sim_q13h.py) left out: per-question recall near 1, small expected sets, and subsets as
small as the plan's filter (14) and vague (10) question types.

Models (all generated, none observed):
- MID: |E| drawn from the expected-set sizes of data/stress/stress_slice.csv, c = min(5, |E|),
  difficulty p ~ Beta(a, b), hits ~ Binomial(c, p), recall@5 = hits / |E| (as in sim_q13h.py).
- CEIL: |E| in {1, 2, 3} with probabilities 0.5, 0.3, 0.2 (recall@5 can always reach 1),
  p ~ Beta(a, 1), hits ~ Binomial(|E|, p).

Part A, one system's mean recall, coverage of four 95% intervals at CEIL: Student t clipped to
[0, 1]; t with a degenerate rule (all values 1 -> [Clopper-Pearson lower bound on the share at 1,
1]); percentile bootstrap; BCa bootstrap (a degenerate BCa replication counts as a miss).
Part B, paired tests under the null at CEIL: Type I of the paired t-test (all-zero differences give
p = 1) and of a sign-flip test.
Part C, the beta-on-sum interval for one mean: with s = sum of per-question recall over n questions,
lower = Beta^-1(0.025; s, n - s + 1) (0 when s = 0), upper = Beta^-1(0.975; s + 1, n - s)
(1 when s = n). For 0/1 data this is Clopper-Pearson. Coverage and width against Student t, at MID
and CEIL.
Part D, coverage of the paired Student t interval when one arm is near the ceiling (A at CEIL
Beta(12, 1); B a degraded copy of A on the same questions).

Run: python -B docs/research/sim_q13h_ceiling.py  (system Python 3.9.13, numpy 1.23.5, scipy 1.7.3)
Seed 20261212 is the only source of randomness.
"""

import csv
import math
import os
import sys

import numpy as np
from scipy import stats

SEED = 20261212
CSV_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "stress", "stress_slice.csv"
)
CEIL_SIZES = np.array([1, 2, 3])
CEIL_PROBS = np.array([0.5, 0.3, 0.2])
R = 2000
R_FAST = 4000
B = 1999
M_SIGN = 1999
TRUTH = 2_000_000
Z_LO = float(stats.norm.ppf(0.025))
Z_HI = float(stats.norm.ppf(0.975))


def stress_sizes():
    sizes = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sizes.append(len([t for t in row["expected_listing_ids"].split(";") if t.strip()]))
    vals, counts = np.unique(np.array(sizes), return_counts=True)
    return vals, counts / counts.sum(), len(sizes)


def draw_mid(rng, shape, a, b, vals, probs):
    e = rng.choice(vals, size=shape, p=probs)
    c = np.minimum(5, e)
    return rng.binomial(c, rng.beta(a, b, size=shape)) / e


def draw_ceil(rng, shape, a, b=1.0):
    e = rng.choice(CEIL_SIZES, size=shape, p=CEIL_PROBS)
    p = rng.beta(a, b, size=shape)
    return e, p


def bca(x, bmeans):
    n = len(x)
    m = x.mean()
    less = np.count_nonzero(bmeans < m - 1e-12)
    eq = np.count_nonzero(np.abs(bmeans - m) <= 1e-12)
    prop = (less + 0.5 * eq) / len(bmeans)
    if prop <= 0.0 or prop >= 1.0:
        return None
    z0 = stats.norm.ppf(prop)
    jack = (x.sum() - x) / (n - 1)
    u = jack.mean() - jack
    ss = float(np.sum(u * u))
    if ss == 0.0:
        return None
    acc = float(np.sum(u**3)) / (6.0 * ss**1.5)
    out = []
    for z in (Z_LO, Z_HI):
        den = 1.0 - acc * (z0 + z)
        if abs(den) < 1e-12:
            return None
        out.append(stats.norm.cdf(z0 + (z0 + z) / den))
    if out[0] > out[1]:
        return None
    lo, hi = np.quantile(bmeans, out)
    return float(lo), float(hi)


def beta_on_sum(s, n):
    lo = np.where(s > 0, stats.beta.ppf(0.025, np.maximum(s, 1e-12), n - s + 1), 0.0)
    hi = np.where(s < n, stats.beta.ppf(0.975, s + 1, np.maximum(n - s, 1e-12)), 1.0)
    return lo, hi


def part_a_b(rng):
    print("## Parts A and B: near-ceiling single means and paired Type I (R = 2000, B = 1999)\n")
    print(
        "| Scenario | n | true mean | share all-ones | t clipped | t + degenerate rule | "
        "percentile "
        "| BCa (degenerate = miss) | BCa degenerate | t-test Type I | sign-flip Type I "
        "| share d all zero |"
    )
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for name, a in (("CEIL12", 12.0), ("CEIL30", 30.0)):
        e, p = draw_ceil(rng, TRUTH, a)
        mu = float((rng.binomial(e, p) / e).mean())
        for n in (10, 14, 44):
            tcrit = float(stats.t.ppf(0.975, n - 1))
            cov = {"t": 0, "tdeg": 0, "pct": 0, "bca": 0}
            ones = bca_deg = 0
            for _ in range(R):
                e, p = draw_ceil(rng, n, a)
                x = rng.binomial(e, p) / e
                m = float(x.mean())
                sd = float(x.std(ddof=1))
                h = tcrit * sd / math.sqrt(n)
                lo, hi = max(0.0, m - h), min(1.0, m + h)
                cov["t"] += lo <= mu <= hi
                if sd == 0.0 and m == 1.0:
                    ones += 1
                    lo2 = float(stats.beta.ppf(0.025, n, 1))
                    cov["tdeg"] += lo2 <= mu <= 1.0
                else:
                    cov["tdeg"] += lo <= mu <= hi
                bm = x[rng.integers(0, n, size=(B, n))].mean(axis=1)
                plo, phi = np.quantile(bm, [0.025, 0.975])
                cov["pct"] += plo <= mu <= phi
                r = bca(x, bm)
                if r is None:
                    bca_deg += 1
                else:
                    cov["bca"] += r[0] <= mu <= r[1]
            rej_t = rej_s = zero = 0
            for _ in range(R):
                e, p = draw_ceil(rng, n, a)
                d = rng.binomial(e, p) / e - rng.binomial(e, p) / e
                if not np.any(d):
                    zero += 1
                    continue
                p_t = 0.0 if np.all(d == d[0]) else float(stats.ttest_1samp(d, 0.0).pvalue)
                rej_t += p_t < 0.05
                s = rng.integers(0, 2, size=(M_SIGN, n)) * 2.0 - 1.0
                stat = np.abs(s @ d) / n
                p_s = (np.count_nonzero(stat >= abs(d.mean()) - 1e-12) + 1) / (M_SIGN + 1)
                rej_s += p_s < 0.05
            f = {k: v / R for k, v in cov.items()}
            print(
                f"| {name} | {n} | {mu:.4f} | {ones / R:.3f} | {f['t']:.4f} | {f['tdeg']:.4f} "
                f"| {f['pct']:.4f} | {f['bca']:.4f} | {bca_deg} | {rej_t / R:.4f} "
                f"| {rej_s / R:.4f} | {zero / R:.3f} |"
            )
    print()


def part_c(rng, vals, probs):
    print(f"## Part C: beta-on-sum interval against Student t, one mean (R = {R_FAST})\n")
    print(
        "| Cell | n | true mean | beta-on-sum coverage | mean width | t coverage | t mean width |"
    )
    print("| --- | --- | --- | --- | --- | --- | --- |")
    cells = [
        ("MID U", "mid", 0.5, 0.5),
        ("MID M", "mid", 2.0, 2.0),
        ("MID EASY", "mid", 4.0, 1.0),
        ("MID HARD", "mid", 1.0, 4.0),
        ("CEIL12", "ceil", 12.0, 1.0),
        ("CEIL30", "ceil", 30.0, 1.0),
    ]

    def draw(kind, shape, a, b):
        if kind == "mid":
            return draw_mid(rng, shape, a, b, vals, probs)
        e, p = draw_ceil(rng, shape, a, b)
        return rng.binomial(e, p) / e

    for name, kind, a, b in cells:
        mu = float(draw(kind, TRUTH, a, b).mean())
        for n in (10, 14, 44, 59):
            x = draw(kind, (R_FAST, n), a, b)
            s = x.sum(axis=1)
            m = x.mean(axis=1)
            sd = x.std(axis=1, ddof=1)
            lo, hi = beta_on_sum(s, n)
            cb = float(np.mean((lo <= mu) & (mu <= hi)))
            h = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
            tl, th = np.maximum(0.0, m - h), np.minimum(1.0, m + h)
            ct = float(np.mean((tl <= mu) & (mu <= th)))
            print(
                f"| {name} | {n} | {mu:.3f} | {cb:.4f} | {float(np.mean(hi - lo)):.3f} | {ct:.4f} "
                f"| {float(np.mean(th - tl)):.3f} |"
            )
    print()


def part_d(rng):
    print(f"## Part D: paired Student t interval, one arm near the ceiling (R = {R_FAST})\n")
    print(
        "| Case (A at CEIL12; B on the same questions) | n | true difference B - A | t coverage "
        "| share sd = 0 |"
    )
    print("| --- | --- | --- | --- | --- |")
    cases = [
        ("B = A - 0.05", lambda q: np.maximum(0.0, q - 0.05)),
        ("B = 0.75 A", lambda q: 0.75 * q),
        ("B = 0.5 A", lambda q: 0.5 * q),
    ]
    for n in (10, 14, 44):
        for label, fb in cases:
            e, q = draw_ceil(rng, TRUTH, 12.0)
            delta = float(((rng.binomial(e, fb(q)) - rng.binomial(e, q)) / e).mean())
            e, q = draw_ceil(rng, (R_FAST, n), 12.0)
            d = (rng.binomial(e, fb(q)) - rng.binomial(e, q)) / e
            m = d.mean(axis=1)
            sd = d.std(axis=1, ddof=1)
            h = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
            cov = float(np.mean((m - h <= delta) & (delta <= m + h)))
            print(f"| {label} | {n} | {delta:.4f} | {cov:.4f} | {float(np.mean(sd == 0)):.3f} |")
    print()


def main():
    rng = np.random.Generator(np.random.PCG64(SEED))
    vals, probs, rows = stress_sizes()
    if rows != 300:
        sys.stderr.write(f"stress slice has {rows} rows, expected 300; no report written\n")
        return 1
    print("# Q13h addendum: near-ceiling cells and the beta-on-sum interval\n")
    print(
        "Worked calculation, not a source. The data are generated from the stated models, not "
        f"observed. Seed {SEED}. Monte Carlo SE is about 0.005 for a coverage near 0.95 at R = "
        "2000 "
        "and about 0.0035 at R = 4000.\n"
    )
    part_a_b(rng)
    part_c(rng, vals, probs)
    part_d(rng)
    return 0


if __name__ == "__main__":
    sys.exit(main())
