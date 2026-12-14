"""Unit tests for eval.stats against closed-form and published reference values (research D15)."""

import math

import pytest

from eval.stats import (
    beta_on_sum_ci,
    betainc,
    betaincinv,
    clopper_pearson_ci,
    fragility_count,
    holm_adjust,
    paired_t_comparison,
    t_cdf,
    t_ppf,
)


def test_betainc_matches_closed_form_identities() -> None:
    assert betainc(1.0, 1.0, 0.37) == pytest.approx(0.37, abs=1e-12)
    assert betainc(2.0, 1.0, 0.6) == pytest.approx(0.36, abs=1e-12)
    assert betainc(1.0, 2.0, 0.4) == pytest.approx(1.0 - 0.6**2, abs=1e-12)
    assert betainc(5.5, 5.5, 0.5) == pytest.approx(0.5, abs=1e-12)
    assert betainc(3.0, 2.0, 0.0) == 0.0
    assert betainc(3.0, 2.0, 1.0) == 1.0


def test_betaincinv_round_trips_and_handles_endpoints() -> None:
    assert betaincinv(3.0, 7.0, 0.0) == 0.0
    assert betaincinv(3.0, 7.0, 1.0) == 1.0
    x = betaincinv(4.2, 2.8, 0.025)
    assert betainc(4.2, 2.8, x) == pytest.approx(0.025, abs=1e-12)


def test_t_distribution_matches_reference_values() -> None:
    # Research D15 quotes t(0.975, 43) = 2.016692 from scipy 1.7.3.
    assert t_ppf(0.975, 43) == pytest.approx(2.016692, abs=1e-6)
    assert t_ppf(0.025, 43) == pytest.approx(-2.016692, abs=1e-6)
    assert t_ppf(0.5, 10) == 0.0
    # df=1 is Cauchy: CDF(1) = 0.75, PPF(0.75) = 1.0.
    assert t_cdf(1.0, 1) == pytest.approx(0.75, abs=1e-12)
    assert t_ppf(0.75, 1) == pytest.approx(1.0, abs=1e-12)
    assert t_cdf(2.016692, 43) == pytest.approx(0.975, abs=1e-6)


def test_clopper_pearson_and_beta_on_sum_agree_on_binary_data() -> None:
    # Research Q13e: at n = 44, k = 44, Clopper-Pearson lower bound is 0.920 (rounded).
    lo, hi = clopper_pearson_ci(44, 44)
    assert lo == pytest.approx(0.91958, abs=1e-4)
    assert hi == 1.0
    # Exact match with beta_on_sum_ci on 0/1 inputs.
    scores = [1.0] * 30 + [0.0] * 14
    assert beta_on_sum_ci(scores) == pytest.approx(clopper_pearson_ci(30, 44), abs=1e-12)
    # Clopper-Pearson lower/upper for k=0, n=16: upper = 1 - 0.025^(1/16).
    lo0, hi0 = clopper_pearson_ci(0, 16)
    assert lo0 == 0.0
    assert hi0 == pytest.approx(1.0 - 0.025 ** (1.0 / 16.0), abs=1e-12)


def test_beta_on_sum_handles_fractional_near_ceiling_scores() -> None:
    lo, hi = beta_on_sum_ci([1.0, 0.5, 1.0, 1.0])
    assert 0.0 < lo < 3.5 / 4.0 < hi < 1.0


def test_paired_t_degenerate_rules_follow_d15() -> None:
    same = paired_t_comparison([0.5, 1.0, 0.0], [0.5, 1.0, 0.0])
    assert same.identical is True
    assert same.p_value == 1.0
    assert (same.ci_low, same.ci_high) == (0.0, 0.0)

    const = paired_t_comparison([0.6, 0.8, 1.0, 0.4], [0.4, 0.6, 0.8, 0.2])
    assert const.constant_nonzero is True
    assert const.mean_diff == pytest.approx(0.2, abs=1e-12)
    assert const.p_value == pytest.approx(2.0 ** (1 - 4), abs=1e-12)
    assert (const.ci_low, const.ci_high) == pytest.approx((0.2, 0.2), abs=1e-12)


def _paired_with_t(z: list[float], mean: float, t_target: float) -> tuple[list[float], list[float]]:
    """Paired scores whose differences have the given mean and t statistic t_target.

    The differences are mean + c * z with z of mean 0 and sample SD sd_z, so their sample SD is
    c * sd_z. Choosing SD = mean * sqrt(n) / t_target gives t = mean / (SD / sqrt(n)) = t_target.
    The construction uses only arithmetic and the published t value, not eval.stats.
    """
    n = len(z)
    assert sum(z) == 0
    sd_z = math.sqrt(sum(v * v for v in z) / (n - 1))
    sd = mean * math.sqrt(n) / t_target
    c = sd / sd_z
    base = 0.5
    return [base + mean + c * v for v in z], [base] * n


# z[] has mean 0. Sample SD of Z5 is sqrt(4 / 4) = 1; of Z10 it is sqrt(8 / 9).
Z5 = [-1.0, -1.0, 0.0, 1.0, 1.0]
Z10 = [-1.0, -1.0, -1.0, -1.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0]


@pytest.mark.parametrize(
    ("z", "mean", "t_target", "expected_p", "expected_lo", "expected_hi"),
    [
        # n = 5, df = 4: t(0.975, 4) = 2.776445, so two-sided p = 0.05.
        # SD = 0.2 * sqrt(5) / 2.776445 = 0.161074. The 95% interval is
        # 0.2 +/- 2.776445 * SD / sqrt(5) = 0.2 +/- 2.776445 * 0.2 / 2.776445 = 0.2 +/- 0.2.
        (Z5, 0.2, 2.776445, 0.05, 0.0, 0.4),
        # n = 10, df = 9: t(0.975, 9) = 2.262157, so two-sided p = 0.05.
        # SD = 0.3 * sqrt(10) / 2.262157 = 0.419371. The 95% interval is
        # 0.3 +/- 2.262157 * 0.3 / 2.262157 = 0.3 +/- 0.3.
        (Z10, 0.3, 2.262157, 0.05, 0.0, 0.6),
        # n = 10, df = 9: t(0.995, 9) = 3.249836, so two-sided p = 0.01.
        # SD = 0.2 * sqrt(10) / 3.249836 = 0.194612. The 95% interval uses t(0.975, 9):
        # 0.2 +/- 2.262157 * 0.2 / 3.249836 = 0.2 +/- 0.139217 = [0.060783, 0.339217].
        (Z10, 0.2, 3.249836, 0.01, 0.060783, 0.339217),
    ],
)
def test_paired_t_comparison_matches_published_t_values(
    z: list[float],
    mean: float,
    t_target: float,
    expected_p: float,
    expected_lo: float,
    expected_hi: float,
) -> None:
    a, b = _paired_with_t(z, mean, t_target)
    res = paired_t_comparison(a, b)
    assert res.n == len(z)
    assert res.mean_diff == pytest.approx(mean, abs=1e-9)
    assert res.t_stat == pytest.approx(t_target, abs=1e-9)
    assert res.p_value == pytest.approx(expected_p, abs=1e-6)
    assert res.ci_low == pytest.approx(expected_lo, abs=1e-6)
    assert res.ci_high == pytest.approx(expected_hi, abs=1e-6)


def test_holm_adjust_preserves_order_and_monotonicity() -> None:
    assert holm_adjust([0.04, 0.01]) == pytest.approx([0.04, 0.02], abs=1e-12)
    assert holm_adjust([0.03, 0.02]) == pytest.approx([0.04, 0.04], abs=1e-12)
    assert holm_adjust([0.8, 0.01]) == pytest.approx([0.8, 0.02], abs=1e-12)


def test_fragility_count_zeros_largest_winner_favouring_diffs_first() -> None:
    # Already >= 0.05 -> fragility 0.
    assert fragility_count([0.1, -0.1, 0.2], [0.5]) == 0
    # Clear positive diffs with Holm partner p=0.5 (first step threshold 0.025).
    diffs = [0.5, 0.5, 0.4, 0.3, 0.3, 0.2, 0.2, 0.1]
    count = fragility_count(diffs, [0.5], alpha=0.05)
    assert count >= 1
    zeroed = sorted(range(len(diffs)), key=lambda i: -diffs[i])[:count]
    work = [0.0 if i in zeroed else d for i, d in enumerate(diffs)]
    p_after = paired_t_comparison(work, [0.0] * len(diffs)).p_value
    assert holm_adjust([p_after, 0.5])[0] >= 0.05


def test_fragility_count_is_the_smallest_zeroing_that_reaches_alpha() -> None:
    # Holm family of two with the other raw p = 0.5: the winner's first-step threshold is 0.025.
    # Zeroing the largest favouring differences in order gives Holm-adjusted p (computed with
    # paired_t_comparison and holm_adjust) of 0.0062, 0.0166, 0.0407, 0.0997 after 1 to 4 zeroings.
    diffs = [0.5, 0.5, 0.4, 0.3, 0.3, 0.2, 0.2, 0.1]
    others = [0.5]
    count = fragility_count(diffs, others, alpha=0.05)
    assert count == 4
    order = sorted(range(len(diffs)), key=lambda i: -diffs[i])

    def holm_after_zeroing(k: int) -> float:
        work = list(diffs)
        for i in order[:k]:
            work[i] = 0.0
        p = paired_t_comparison(work, [0.0] * len(diffs)).p_value
        return holm_adjust([p, *others])[0]

    assert holm_after_zeroing(count - 1) < 0.05
    assert holm_after_zeroing(count) >= 0.05


def test_fragility_count_returns_ints_in_normal_cases() -> None:
    # None is the plan's answer when zeroing every favouring question never reaches alpha. The
    # code comment gives the argument that this cannot happen: zeroing all but one favouring
    # question already leaves p at or above alpha, so the count is always below the number of
    # favouring questions. Test that boundary, and the unchanged values in normal cases.
    diffs = [0.5, 0.5, 0.4, 0.3, 0.3, 0.2, 0.2, 0.1]
    assert fragility_count(diffs, [0.5], alpha=0.05) == 4
    assert fragility_count(diffs, [], alpha=0.05) == 5
    assert fragility_count([0.1, -0.1, 0.2], [0.5]) == 0
    order = sorted(range(len(diffs)), key=lambda i: -diffs[i])
    work = list(diffs)
    for i in order[:7]:
        work[i] = 0.0
    p_one_left = paired_t_comparison(work, [0.0] * len(diffs)).p_value
    assert holm_adjust([p_one_left, 0.5])[0] >= 0.05
