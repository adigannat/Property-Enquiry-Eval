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


def test_paired_t_comparison_matches_hand_arithmetic() -> None:
    # diffs = [0.4, 0.2, 0.0, 0.2]: mean = 0.2, var = (0.04 + 0 + 0.04 + 0) / 3 = 0.08/3.
    # se = sqrt(0.02/3), t = 0.2 / se = sqrt(6), df = 3, p = betainc(1.5, 0.5, 3 / 9).
    a = [0.8, 0.6, 0.5, 0.4]
    b = [0.4, 0.4, 0.5, 0.2]
    res = paired_t_comparison(a, b)
    expected_se = math.sqrt((0.08 / 3.0) / 4.0)
    expected_t = 0.2 / expected_se
    expected_p = betainc(1.5, 0.5, 3.0 / (3.0 + expected_t * expected_t))
    expected_half = t_ppf(0.975, 3) * expected_se
    assert res.mean_diff == pytest.approx(0.2, abs=1e-12)
    assert res.t_stat == pytest.approx(expected_t, abs=1e-12)
    assert res.p_value == pytest.approx(expected_p, abs=1e-12)
    assert res.ci_low == pytest.approx(0.2 - expected_half, abs=1e-12)
    assert res.ci_high == pytest.approx(0.2 + expected_half, abs=1e-12)
    assert (res.wins_a, res.wins_b, res.ties) == (3, 0, 1)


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
