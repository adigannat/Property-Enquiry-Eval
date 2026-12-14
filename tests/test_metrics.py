"""Hand-computed tests for eval.metrics (plan section 4; research D15, D16, D19, D26).

Listings are read from data/listings/listings.jsonl, which is invented. The appendix_f fixtures are
small hand-built qrels, so this file does not read data/external/. Each expected value is worked
out by hand in a comment above it.
"""

import pytest

from eval.metrics import (
    answer_figures,
    appendix_f,
    count_over_k,
    is_supported,
    mean_ceiling,
    no_match_counts,
    rate_with_ci,
    recall_ceiling,
    supported_answers,
)
from src.answer.template import Answer, Citation
from src.listings import read_listings

LISTINGS = {row["listing_id"]: row for row in read_listings()}

# L-0001: available 3-bedroom apartment for rent, Ulvane Residences, not stale.
L1_STATED = (
    ("listing_type", "rent"),
    ("property_type", "apartment"),
    ("bedrooms", 3),
    ("building", "Ulvane Residences"),
    ("community", "Jumeirah Lake Towers"),
    ("annual_rent_aed", 190000),
    ("furnishing", "furnished"),
    ("size_sqft", 1570),
    ("status", "available"),
)
# L-0203: sold 3-bedroom apartment for sale, Tirnova Quarter, stale.
L203_STATED = (
    ("listing_type", "sale"),
    ("property_type", "apartment"),
    ("bedrooms", 3),
    ("building", "Tirnova Quarter"),
    ("community", "Downtown Dubai"),
    ("price_aed", 3115000),
    ("furnishing", "furnished"),
    ("size_sqft", 1635),
    ("status", "sold"),
)
WRONG_RENT_L1 = tuple((f, 185000 if f == "annual_rent_aed" else v) for f, v in L1_STATED)
SOLD_AS_AVAILABLE_L203 = tuple((f, "available" if f == "status" else v) for f, v in L203_STATED)


def _citation(listing_id: str, stated: tuple[tuple[str, object], ...]) -> Citation:
    return Citation(listing_id, f"{listing_id}: a test sentence.", stated)


def _answer(*citations: Citation, no_match: bool = False) -> Answer:
    return Answer(
        question="a test question",
        configuration="bm25",
        cited_set_rule="verified",
        retrieved=tuple(citation.listing_id for citation in citations),
        no_match=no_match,
        citations=tuple(citations),
        stale_mentions=(),
        unchecked_phrases=(),
        predicates_parsed=True,
        text="",
    )


# recall_ceiling


def test_recall_ceiling_is_capped_at_k_when_expected_exceeds_k() -> None:
    # n = 7, k = 5: min(5, 7) / 7 = 5 / 7.
    assert recall_ceiling(7, 5) == pytest.approx(5 / 7)


def test_recall_ceiling_is_one_when_k_reaches_the_expected_count() -> None:
    # n = 2, k = 5: min(5, 2) / 2 = 2 / 2 = 1.
    assert recall_ceiling(2, 5) == 1.0


def test_recall_ceiling_at_k_one_is_one_over_n() -> None:
    # n = 4, k = 1: min(1, 4) / 4 = 1 / 4.
    assert recall_ceiling(4, 1) == 0.25


def test_recall_ceiling_rejects_zero_expected_count_and_zero_k() -> None:
    with pytest.raises(ValueError):
        recall_ceiling(0, 3)
    with pytest.raises(ValueError):
        recall_ceiling(3, 0)


# mean_ceiling


def test_mean_ceiling_averages_the_question_ceilings() -> None:
    # k = 3. n = 5 gives 3 / 5 = 0.6; n = 2 gives min(3, 2) / 2 = 1. Mean = (0.6 + 1) / 2 = 0.8.
    assert mean_ceiling([5, 2], 3) == pytest.approx(0.8)


def test_mean_ceiling_of_equal_counts_is_that_ceiling() -> None:
    # k = 1. Four questions with n = 4 each give 1 / 4. Mean = 1 / 4.
    assert mean_ceiling([4, 4, 4, 4], 1) == pytest.approx(0.25)


def test_mean_ceiling_mixes_capped_and_uncapped_questions() -> None:
    # k = 2. n = 1 gives min(2, 1) / 1 = 1; n = 2 gives 2 / 2 = 1; n = 3 gives 2 / 3.
    # Mean = (1 + 1 + 2/3) / 3 = (8/3) / 3 = 8/9.
    assert mean_ceiling([1, 2, 3], 2) == pytest.approx(8 / 9)


def test_mean_ceiling_rejects_empty_input() -> None:
    with pytest.raises(ValueError):
        mean_ceiling([], 3)


# count_over_k


def test_count_over_k_counts_strictly_above_k() -> None:
    # k = 3. 5 and 8 are above 3; 1 and 3 are not (3 is equal, not above). Count = 2.
    assert count_over_k([1, 3, 5, 8], 3) == 2


def test_count_over_k_is_zero_when_every_count_equals_k() -> None:
    # k = 2. None of 2, 2, 2 is above 2. Count = 0.
    assert count_over_k([2, 2, 2], 2) == 0


def test_count_over_k_at_k_one_counts_every_count_above_one() -> None:
    # k = 1. 6 and 4 are above 1; 1 is not. Count = 2.
    assert count_over_k([6, 4, 1], 1) == 2


def test_count_over_k_rejects_empty_zero_count_and_zero_k() -> None:
    with pytest.raises(ValueError):
        count_over_k([], 3)
    with pytest.raises(ValueError):
        count_over_k([0, 4], 3)
    with pytest.raises(ValueError):
        count_over_k([4], 0)


# is_supported


def test_correct_citation_of_available_listing_is_supported() -> None:
    # L-0001 is stated with its stored values and is not stale, so the three rules all pass.
    assert is_supported(_answer(_citation("L-0001", L1_STATED)), LISTINGS) is True


def test_correct_citation_of_stale_listing_stated_as_sold_is_supported() -> None:
    # L-0203 is stale, but it is stated as sold. Rule 3 applies only to "available", and the
    # stated values match the stored ones, so the answer passes.
    assert is_supported(_answer(_citation("L-0203", L203_STATED)), LISTINGS) is True


def test_wrong_stated_value_is_unsupported() -> None:
    # The stated rent is 185,000 and the stored rent is 190,000, so rule 2 fails.
    assert is_supported(_answer(_citation("L-0001", WRONG_RENT_L1)), LISTINGS) is False


def test_unknown_cited_id_is_unsupported() -> None:
    # L-9999 is not in the dataset, so rule 1 fails whatever the stated values say.
    assert is_supported(_answer(_citation("L-9999", L1_STATED)), LISTINGS) is False


def test_sold_listing_stated_as_available_is_unsupported_by_rule_two() -> None:
    # L-0203 is stored as "sold". Stating "available" fails rule 2 against the stored status.
    assert is_supported(_answer(_citation("L-0203", SOLD_AS_AVAILABLE_L203)), LISTINGS) is False


def test_rule_three_alone_rejects_a_stale_listing_stated_as_available() -> None:
    # A copy of L-0203 whose stored status is "available" while stale stays true. The stated
    # values match the copy, so rule 2 passes and only rule 3 can fail.
    stale_copy = dict(LISTINGS["L-0203"], status="available")
    answer = _answer(_citation("L-0203", SOLD_AS_AVAILABLE_L203))
    assert is_supported(answer, {"L-0203": stale_copy}) is False


def test_stated_field_the_listing_does_not_have_is_unsupported() -> None:
    # The citation states a parking count, which no listing row carries, so rule 2 fails.
    stated = L1_STATED + (("parking_spaces", 2),)
    assert is_supported(_answer(_citation("L-0001", stated)), LISTINGS) is False


def test_one_bad_citation_makes_the_whole_answer_unsupported() -> None:
    # The first citation is correct; the second cites an unknown ID. Every citation must pass.
    answer = _answer(_citation("L-0001", L1_STATED), _citation("L-9999", L1_STATED))
    assert is_supported(answer, LISTINGS) is False


def test_claim_with_no_citation_passes_the_rules_vacuously() -> None:
    # Literal reading: with no citation no rule can fail, so the answer counts as supported.
    assert is_supported(_answer(), LISTINGS) is True


def test_no_match_answer_has_no_support_check() -> None:
    with pytest.raises(ValueError):
        is_supported(_answer(no_match=True), LISTINGS)


# supported_answers


def test_supported_answers_counts_supported_over_claim_making_answers() -> None:
    # Two claims: L-0001 is correct (supported); L-9999 is unknown (unsupported). The no-match
    # answer makes no claim and is left out. Result: 1 supported of 2 claims.
    answers = [
        _answer(_citation("L-0001", L1_STATED)),
        _answer(_citation("L-9999", L1_STATED)),
        _answer(no_match=True),
    ]
    assert supported_answers(answers, LISTINGS) == (1, 2)


def test_supported_answers_counts_each_unsupported_claim_in_the_denominator() -> None:
    # Three claims: a correct L-0001 (supported); a wrong rent for L-0001 (unsupported); a sold
    # L-0203 stated as available (unsupported). Result: 1 supported of 3 claims.
    answers = [
        _answer(_citation("L-0001", L1_STATED)),
        _answer(_citation("L-0001", WRONG_RENT_L1)),
        _answer(_citation("L-0203", SOLD_AS_AVAILABLE_L203)),
    ]
    assert supported_answers(answers, LISTINGS) == (1, 3)


def test_supported_answers_with_only_no_match_answers_has_no_claims() -> None:
    # Three no-match answers make no claim: the count is (0, 0), which is a count, not a rate.
    assert supported_answers([_answer(no_match=True)] * 3, LISTINGS) == (0, 0)


def test_supported_answers_rejects_empty_input() -> None:
    with pytest.raises(ValueError):
        supported_answers([], LISTINGS)


# no_match_counts


def test_no_match_counts_on_a_mixed_set() -> None:
    # Q1 and Q2 expect no match; Q1 and Q3 are answered no match.
    # correct = Q1 = 1. given = Q1, Q3 = 2. expected = Q1, Q2 = 2. wrongly declined = Q3 = 1.
    # answerable = Q3, Q4, Q5, Q6 = 4. attempted answerable = Q4, Q5, Q6 = 3, and 4 = 1 + 3.
    expected = [True, True, False, False, False, False]
    answered = [True, False, True, False, False, False]
    assert no_match_counts(expected, answered) == {
        "correct": 1,
        "given": 2,
        "expected": 2,
        "wrongly_declined": 1,
        "answerable": 4,
        "attempted_answerable": 3,
    }


def test_no_match_counts_with_only_answerable_questions_none_declined() -> None:
    # Five answerable questions, none answered no match: correct 0, given 0, expected 0,
    # wrongly declined 0, answerable 5, attempted 5.
    assert no_match_counts([False] * 5, [False] * 5) == {
        "correct": 0,
        "given": 0,
        "expected": 0,
        "wrongly_declined": 0,
        "answerable": 5,
        "attempted_answerable": 5,
    }


def test_no_match_counts_when_every_no_match_is_found() -> None:
    # Expected [T, T, F] and answered [T, T, F]: correct 2, given 2, expected 2, wrongly declined 0,
    # answerable 1, attempted 1.
    assert no_match_counts([True, True, False], [True, True, False]) == {
        "correct": 2,
        "given": 2,
        "expected": 2,
        "wrongly_declined": 0,
        "answerable": 1,
        "attempted_answerable": 1,
    }


def test_no_match_counts_rejects_length_mismatch_empty_input_and_non_booleans() -> None:
    with pytest.raises(ValueError):
        no_match_counts([True], [True, False])
    with pytest.raises(ValueError):
        no_match_counts([], [])
    with pytest.raises(ValueError):
        no_match_counts([True], [None])


# rate_with_ci


def test_rate_with_ci_all_successes_has_closed_form_lower_bound() -> None:
    # 44 of 44: rate 1. With k = n the exact lower bound is 0.025 ** (1 / 44) and the upper is 1.
    result = rate_with_ci(44, 44)
    assert result["rate"] == 1.0
    assert result["ci_low"] == pytest.approx(0.025 ** (1 / 44), abs=1e-9)
    assert result["ci_high"] == 1.0


def test_rate_with_ci_no_successes_has_closed_form_upper_bound() -> None:
    # 0 of 16: rate 0, lower 0, and the exact upper bound is 1 - 0.025 ** (1 / 16).
    result = rate_with_ci(0, 16)
    assert result["rate"] == 0.0
    assert result["ci_low"] == 0.0
    assert result["ci_high"] == pytest.approx(1 - 0.025 ** (1 / 16), abs=1e-9)


def test_rate_with_ci_one_of_two_has_closed_form_interval() -> None:
    # 1 of 2: rate 0.5. Beta(1, 2) at 0.025 gives 1 - sqrt(0.975) as the lower bound, and
    # Beta(2, 1) at 0.975 gives sqrt(0.975) as the upper bound.
    result = rate_with_ci(1, 2)
    assert result["rate"] == 0.5
    assert result["ci_low"] == pytest.approx(1 - 0.975**0.5, abs=1e-9)
    assert result["ci_high"] == pytest.approx(0.975**0.5, abs=1e-9)


def test_rate_with_ci_zero_trials_gives_none_not_zero() -> None:
    assert rate_with_ci(0, 0) == {
        "successes": 0,
        "trials": 0,
        "rate": None,
        "ci_low": None,
        "ci_high": None,
    }


def test_rate_with_ci_rejects_impossible_counts() -> None:
    with pytest.raises(ValueError):
        rate_with_ci(1, 0)
    with pytest.raises(ValueError):
        rate_with_ci(-1, 5)
    with pytest.raises(ValueError):
        rate_with_ci(6, 5)
    with pytest.raises(ValueError):
        rate_with_ci(0, -1)


# answer_figures


def test_answer_figures_on_a_mixed_set() -> None:
    expected = [
        frozenset({"L-1", "L-2"}),
        frozenset({"L-3"}),
        None,
        frozenset({"L-7"}),
        frozenset({"L-8", "L-9", "L-10"}),
    ]
    # Q3 is a NO_MATCH question that cites one listing. A real no-match answer cites none, so this
    # is a synthetic case that exercises the empty-E path for outside and floor.
    cited = [("L-1",), ("L-4", "L-5", "L-6"), ("L-12",), (), ("L-8", "L-11")]
    answered = [True, True, True, False, True]
    # Q1: hit. Outside 0. Floor max(0, 1 - 2) = 0. Not cited |{L-1, L-2} - {L-1}| = 1.
    # Q2: miss. Outside 3. Floor max(0, 3 - 1) = 2. Not cited 1.
    # Q3: NO_MATCH answered, so a miss. E is empty, so outside |{L-12}| = 1 and floor
    #     max(0, 1 - 0) = 1. Not cited is not counted, because E is not an answerable set.
    # Q4: unanswered, so it is left out.
    # Q5: hit (L-8). Outside 1 (L-11). Floor max(0, 2 - 3) = 0. Not cited 2 (L-9 and L-10).
    # Totals: answered 4; hits 2; outside 0 + 3 + 1 + 1 = 5; floor 0 + 2 + 1 + 0 = 3;
    # not cited 1 + 1 + 2 = 4.
    figures = answer_figures(expected, cited, answered)
    assert figures == {
        "answered": 4,
        "hits": 2,
        "cited_outside_expected": 5,
        "cited_outside_floor": 3,
        "expected_not_cited": 4,
    }
    assert figures["cited_outside_floor"] <= figures["cited_outside_expected"]


def test_answer_figures_with_nothing_answered_is_all_zero() -> None:
    # Both questions are unanswered, so no question counts and every figure is 0.
    assert answer_figures([frozenset({"L-1"}), None], [(), ()], [False, False]) == {
        "answered": 0,
        "hits": 0,
        "cited_outside_expected": 0,
        "cited_outside_floor": 0,
        "expected_not_cited": 0,
    }


def test_answer_figures_extra_cited_listings_equal_the_floor_here() -> None:
    # One answered question: E = {A} and cited (A, B, C, D). A hit. Outside = |{B, C, D}| = 3.
    # Floor = max(0, 4 - 1) = 3, so the two are equal. Not cited 0.
    assert answer_figures([frozenset({"A"})], [("A", "B", "C", "D")], [True]) == {
        "answered": 1,
        "hits": 1,
        "cited_outside_expected": 3,
        "cited_outside_floor": 3,
        "expected_not_cited": 0,
    }


def test_answer_figures_rejects_duplicate_cited_ids() -> None:
    with pytest.raises(ValueError):
        answer_figures([frozenset({"A"})], [("A", "A")], [True])


def test_answer_figures_rejects_citations_on_an_unanswered_question() -> None:
    with pytest.raises(ValueError):
        answer_figures([frozenset({"A"})], [("A",)], [False])


def test_answer_figures_rejects_an_empty_expected_set() -> None:
    # An empty frozenset is a malformed label. NO_MATCH is None, not an empty set.
    with pytest.raises(ValueError):
        answer_figures([frozenset()], [()], [True])


def test_answer_figures_rejects_length_mismatch_and_empty_input() -> None:
    with pytest.raises(ValueError):
        answer_figures([None], [(), ()], [True])
    with pytest.raises(ValueError):
        answer_figures([], [], [])


# appendix_f
# Appendix F of arXiv:2508.21038 v2. Both metrics use query nodes, joined when two queries share a
# relevant document, with Jaccard weights for strength, as the module's docstring explains.


def test_appendix_f_on_three_queries_in_a_chain() -> None:
    # Relevant sets: q1 = {a, b}, q2 = {b, c}, q3 = {c, d}. Three queries, so |V| = 3.
    # Query edges: (q1, q2) share b and (q2, q3) share c; q1 and q3 share nothing. |E| = 2.
    # Density = 2 * 2 / (3 * 2) = 2/3.
    # Jaccard: q1-q2 = 1 / |{a, b, c}| = 1/3; q2-q3 = 1/3.
    # Strengths: s1 = 1/3, s2 = 2/3, s3 = 1/3. Mean = (4/3) / 3 = 4/9.
    # A document-node reading would give density 1/2, and binary weights a mean strength of 4/3.
    qrels = {"q1": {"a", "b"}, "q2": {"b", "c"}, "q3": {"c", "d"}}
    density, strength = appendix_f(qrels)
    assert density == pytest.approx(2 / 3)
    assert strength == pytest.approx(4 / 9)


def test_appendix_f_with_identical_queries_and_an_isolated_query() -> None:
    # q1 and q2 both have {a, b}; q3 has {c, d}. |V| = 3; the only edge is (q1, q2), so |E| = 1.
    # Density = 2 * 1 / (3 * 2) = 1/3.
    # q1 and q2 have Jaccard 2 / 2 = 1. q3 shares nothing.
    # Strengths: s1 = 1, s2 = 1, s3 = 0. Mean = 2/3.
    qrels = {"q1": {"a", "b"}, "q2": {"a", "b"}, "q3": {"c", "d"}}
    density, strength = appendix_f(qrels)
    assert density == pytest.approx(1 / 3)
    assert strength == pytest.approx(2 / 3)


def test_appendix_f_when_a_single_document_query_shares_a_document() -> None:
    # q1 = {a}; q2 = {a, b}. |V| = 2 and they share a, so |E| = 1: density = 2 * 1 / (2 * 1) = 1.
    # Jaccard = 1 / |{a, b}| = 1/2. Strengths: s1 = 1/2, s2 = 1/2. Mean = 1/2.
    density, strength = appendix_f({"q1": {"a"}, "q2": {"a", "b"}})
    assert density == pytest.approx(1.0)
    assert strength == pytest.approx(0.5)


def test_appendix_f_with_no_shared_documents() -> None:
    # Four queries, each with its own document: no edges. Density 0 / (4 * 3) = 0; strength 0.
    density, strength = appendix_f({f"q{i}": {f"d{i}"} for i in range(4)})
    assert density == 0.0
    assert strength == 0.0


def test_appendix_f_rejects_empty_qrels() -> None:
    with pytest.raises(ValueError):
        appendix_f({})


def test_appendix_f_rejects_a_query_with_no_relevant_document() -> None:
    # A query with no relevant document would count as a zero strength, so it must be omitted.
    with pytest.raises(ValueError):
        appendix_f({"q1": {"a", "b"}, "q2": set()})


def test_appendix_f_rejects_fewer_than_two_queries() -> None:
    # One query gives no node pair, so the density is undefined.
    with pytest.raises(ValueError):
        appendix_f({"q1": {"a", "b"}})
