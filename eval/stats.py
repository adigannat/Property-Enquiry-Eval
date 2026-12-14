"""Standard-library statistics for the evaluation harness (research D15 to D18, D20).

Implements regularised incomplete beta, Student t CDF/quantiles, beta-on-sum single-mean
intervals, Clopper-Pearson proportion intervals, two-sided paired t comparisons with degenerate
rules, Holm step-down adjustment, and the fragility count with no third-party dependencies.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

_DIFF_EPS = 1e-12
_CF_MAXIT = 500
_CF_EPS = 1e-15
_CF_FPMIN = 1e-300
_BISECT_ITERS = 100


@dataclass(frozen=True)
class PairedComparison:
    """Result of comparing two configurations over the same items."""

    n: int
    mean_diff: float
    ci_low: float
    ci_high: float
    p_value: float
    t_stat: float | None
    wins_a: int
    wins_b: int
    ties: int
    identical: bool
    constant_nonzero: bool


def _betacf(a: float, b: float, x: float) -> float:
    """Evaluate the continued fraction for incomplete beta via modified Lentz's method."""
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < _CF_FPMIN:
        d = _CF_FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, _CF_MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < _CF_FPMIN:
            d = _CF_FPMIN
        c = 1.0 + aa / c
        if abs(c) < _CF_FPMIN:
            c = _CF_FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < _CF_FPMIN:
            d = _CF_FPMIN
        c = 1.0 + aa / c
        if abs(c) < _CF_FPMIN:
            c = _CF_FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < _CF_EPS:
            return h
    raise RuntimeError(f"betacf did not converge for a={a}, b={b}, x={x}")


def betainc(a: float, b: float, x: float) -> float:
    """Return the regularised incomplete beta function I_x(a, b)."""
    if a <= 0.0 or b <= 0.0:
        raise ValueError(f"beta shape parameters must be positive, got a={a}, b={b}")
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_front = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    front = math.exp(log_front)
    if x < (a + 1.0) / (a + b + 2.0):
        return min(1.0, max(0.0, front * _betacf(a, b, x) / a))
    return min(1.0, max(0.0, 1.0 - front * _betacf(b, a, 1.0 - x) / b))


def betaincinv(a: float, b: float, q: float) -> float:
    """Return x in [0, 1] such that betainc(a, b, x) == q, using bisection."""
    if a <= 0.0 or b <= 0.0:
        raise ValueError(f"beta shape parameters must be positive, got a={a}, b={b}")
    if not 0.0 <= q <= 1.0:
        raise ValueError(f"quantile q must be in [0, 1], got {q}")
    if q == 0.0:
        return 0.0
    if q == 1.0:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(_BISECT_ITERS):
        mid = 0.5 * (lo + hi)
        if betainc(a, b, mid) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def t_cdf(t: float, df: int) -> float:
    """Return the Student t cumulative distribution function P(T <= t) for df >= 1."""
    if df < 1:
        raise ValueError(f"df must be at least 1, got {df}")
    if t == 0.0:
        return 0.5
    x = df / (df + t * t)
    tail = 0.5 * betainc(0.5 * df, 0.5, x)
    return 1.0 - tail if t > 0.0 else tail


def t_ppf(p: float, df: int) -> float:
    """Return the Student t quantile t(p, df) for 0 < p < 1 and df >= 1."""
    if df < 1:
        raise ValueError(f"df must be at least 1, got {df}")
    if not 0.0 < p < 1.0:
        raise ValueError(f"p must lie strictly between 0 and 1, got {p}")
    if p == 0.5:
        return 0.0
    if p < 0.5:
        return -t_ppf(1.0 - p, df)
    q = 2.0 * (1.0 - p)
    x = betaincinv(0.5 * df, 0.5, q)
    return math.sqrt(df * (1.0 - x) / x)


def beta_on_sum_ci(scores: Sequence[float], alpha: float = 0.05) -> tuple[float, float]:
    """Conservative two-sided interval for bounded [0, 1] per-item scores (research D15).

    Reduces to exact Clopper-Pearson when scores are 0/1.
    """
    if not scores:
        raise ValueError("scores must not be empty")
    if not 0.0 < alpha < 1.0:
        raise ValueError(f"alpha must lie strictly between 0 and 1, got {alpha}")
    for score in scores:
        if not -_DIFF_EPS <= score <= 1.0 + _DIFF_EPS:
            raise ValueError(f"score {score} outside [0, 1]")
    n = len(scores)
    s = min(float(n), max(0.0, float(sum(scores))))
    lower = 0.0 if s <= _DIFF_EPS else betaincinv(s, n - s + 1.0, 0.5 * alpha)
    upper = 1.0 if (n - s) <= _DIFF_EPS else betaincinv(s + 1.0, n - s, 1.0 - 0.5 * alpha)
    return max(0.0, lower), min(1.0, upper)


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided Clopper-Pearson interval for binomial proportion k / n (research D16)."""
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")
    if not 0 <= k <= n:
        raise ValueError(f"k must be between 0 and {n}, got {k}")
    if not 0.0 < alpha < 1.0:
        raise ValueError(f"alpha must lie strictly between 0 and 1, got {alpha}")
    lower = 0.0 if k == 0 else betaincinv(float(k), float(n - k + 1), 0.5 * alpha)
    upper = 1.0 if k == n else betaincinv(float(k + 1), float(n - k), 1.0 - 0.5 * alpha)
    return max(0.0, lower), min(1.0, upper)


def _paired_from_diffs(diffs: Sequence[float], alpha: float = 0.05) -> PairedComparison:
    n = len(diffs)
    if n == 0:
        raise ValueError("diffs must not be empty")
    wins_a = sum(1 for d in diffs if d > _DIFF_EPS)
    wins_b = sum(1 for d in diffs if d < -_DIFF_EPS)
    ties = n - wins_a - wins_b
    if all(abs(d) <= _DIFF_EPS for d in diffs):
        return PairedComparison(
            n=n,
            mean_diff=0.0,
            ci_low=0.0,
            ci_high=0.0,
            p_value=1.0,
            t_stat=None,
            wins_a=0,
            wins_b=0,
            ties=n,
            identical=True,
            constant_nonzero=False,
        )
    if all(abs(d - diffs[0]) <= _DIFF_EPS for d in diffs):
        c = float(diffs[0])
        clipped = max(-1.0, min(1.0, c))
        return PairedComparison(
            n=n,
            mean_diff=c,
            ci_low=clipped,
            ci_high=clipped,
            p_value=float(2.0 ** (1 - n)),
            t_stat=None,
            wins_a=wins_a,
            wins_b=wins_b,
            ties=ties,
            identical=False,
            constant_nonzero=True,
        )
    mean_diff = sum(diffs) / n
    var = sum((d - mean_diff) ** 2 for d in diffs) / (n - 1)
    se = math.sqrt(var / n)
    t_stat = mean_diff / se
    p_value = betainc(0.5 * (n - 1), 0.5, (n - 1) / ((n - 1) + t_stat * t_stat))
    half = t_ppf(1.0 - 0.5 * alpha, n - 1) * se
    return PairedComparison(
        n=n,
        mean_diff=mean_diff,
        ci_low=max(-1.0, mean_diff - half),
        ci_high=min(1.0, mean_diff + half),
        p_value=p_value,
        t_stat=t_stat,
        wins_a=wins_a,
        wins_b=wins_b,
        ties=ties,
        identical=False,
        constant_nonzero=False,
    )


def paired_t_comparison(
    scores_a: Sequence[float], scores_b: Sequence[float], alpha: float = 0.05
) -> PairedComparison:
    """Two-sided paired t-test and clipped Student t interval on per-item differences (D15)."""
    if len(scores_a) != len(scores_b):
        raise ValueError(f"length mismatch: {len(scores_a)} vs {len(scores_b)}")
    if not 0.0 < alpha < 1.0:
        raise ValueError(f"alpha must lie strictly between 0 and 1, got {alpha}")
    diffs = [float(a) - float(b) for a, b in zip(scores_a, scores_b, strict=True)]
    return _paired_from_diffs(diffs, alpha=alpha)


def holm_adjust(p_values: Sequence[float]) -> list[float]:
    """Return step-down Holm adjusted p-values in the original order."""
    if not p_values:
        return []
    for p in p_values:
        if not 0.0 <= p <= 1.0:
            raise ValueError(f"p-value must be in [0, 1], got {p}")
    m = len(p_values)
    order = sorted(range(m), key=lambda idx: p_values[idx])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        candidate = min(1.0, (m - rank) * p_values[idx])
        running_max = max(running_max, candidate)
        adjusted[idx] = running_max
    return adjusted


def fragility_count(
    diffs: Sequence[float],
    other_raw_p_values: Sequence[float] = (),
    alpha: float = 0.05,
) -> int | None:
    """Minimum items zeroed (most favouring the winner first) so Holm-adjusted p >= alpha (D20).

    None means that zeroing every favouring question never brings the Holm-adjusted p to alpha
    or above; the plan's definition (research D20) has no count for that case.
    """
    base = _paired_from_diffs(diffs, alpha=alpha)
    if holm_adjust([base.p_value, *other_raw_p_values])[0] >= alpha:
        return 0
    sign = 1.0 if base.mean_diff >= 0.0 else -1.0
    favouring = sorted(
        (idx for idx, d in enumerate(diffs) if d * sign > _DIFF_EPS),
        key=lambda idx: -(diffs[idx] * sign),
    )
    work = list(diffs)
    for count, idx in enumerate(favouring, start=1):
        work[idx] = 0.0
        cur_p = _paired_from_diffs(work, alpha=alpha).p_value
        if holm_adjust([cur_p, *other_raw_p_values])[0] >= alpha:
            return count
    # Unreachable in exact arithmetic, so None is the stated definition, not a live path.
    # With S the sum and Q the sum of squares, t**2 = S**2 (n - 1) / (n Q - S**2), so |t| > 1
    # is S**2 > Q. Neighbouring significant states cannot change sign: removing a favouring
    # value d from S > sqrt(Q) leaves S > 0, since Q >= d**2. With one favouring value left,
    # S > 0 and the rest are <= 0, so S**2 <= Q and that state is never significant.
    return None
