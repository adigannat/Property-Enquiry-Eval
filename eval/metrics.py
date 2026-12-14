"""Metric functions for the evaluation harness (plan section 4; research D15, D16, D19, D26).

recall@k is not in this module. It is reserved for the owner's hand-written part (plan section 4),
so no function here divides a hit count by the expected count. This module holds the recall ceiling
(research D19), the supported-answer check (plan section 4), the no-match counts and their rates
(research D16), the answer figures (research D26) and the two Appendix F graph metrics.

Functions that take a list of questions raise ValueError on an empty list, so a run with no
questions fails instead of reporting zero. A zero denominator inside a result is reported as None by
rate_with_ci, so a missing denominator stays visible.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection, Mapping, Sequence
from typing import Any

from eval.stats import clopper_pearson_ci
from src.answer.template import Answer

_NO_CLAIM_MESSAGE = "a no-match answer makes no claim, so it has no supported-answer check"


def _require_at_least_one(value: int, name: str) -> None:
    if value < 1:
        raise ValueError(f"{name} must be at least 1, got {value}")


def _require_non_empty(items: Sequence[object], name: str) -> None:
    if len(items) == 0:
        raise ValueError(f"{name} must not be empty")


def recall_ceiling(expected_count: int, k: int) -> float:
    """Return min(k, n) / n, the highest uncapped recall@k reachable with n expected listings.

    This is the ceiling of research D19. It depends only on n = |E| and k, so every retriever shares
    it for a question.
    """
    _require_at_least_one(expected_count, "expected_count")
    _require_at_least_one(k, "k")
    return min(k, expected_count) / expected_count


def mean_ceiling(expected_counts: Sequence[int], k: int) -> float:
    """Return the mean of recall_ceiling over the answerable questions (research D19)."""
    _require_non_empty(expected_counts, "expected_counts")
    return sum(recall_ceiling(n, k) for n in expected_counts) / len(expected_counts)


def count_over_k(expected_counts: Sequence[int], k: int) -> int:
    """Return the number of questions whose expected count is greater than k (research D19)."""
    _require_non_empty(expected_counts, "expected_counts")
    _require_at_least_one(k, "k")
    for n in expected_counts:
        _require_at_least_one(n, "expected count")
    return sum(1 for n in expected_counts if n > k)


def is_supported(answer: Answer, listings: Mapping[str, Mapping[str, Any]]) -> bool:
    """Return True when an answer that makes a claim passes the three rules of plan section 4.

    The rules: (1) every cited ID exists in listings; (2) every (field, value) that a citation
    states equals the listing's stored value, and a field the listing does not have fails;
    (3) no cited listing whose stored stale flag is true is stated with status "available".

    An answer with no citations passes all three rules vacuously. That is the literal reading, and
    it means a claim that cites nothing counts as supported. The owner may want to change this.
    Raises ValueError for a no-match answer, which makes no claim.
    """
    if answer.no_match:
        raise ValueError(_NO_CLAIM_MESSAGE)
    for citation in answer.citations:
        listing_id = citation.listing_id
        if listing_id not in listings:
            return False
        row = listings[listing_id]
        for field, value in citation.stated:
            if field not in row or row[field] != value:
                return False
        if row["stale"] and ("status", "available") in citation.stated:
            return False
    return True


def supported_answers(
    answers: Sequence[Answer], listings: Mapping[str, Mapping[str, Any]]
) -> tuple[int, int]:
    """Return (supported, claim_making) over the answers that are not no-match (plan section 4)."""
    _require_non_empty(answers, "answers")
    claims = [answer for answer in answers if not answer.no_match]
    supported = sum(1 for answer in claims if is_supported(answer, listings))
    return supported, len(claims)


def no_match_counts(
    expected_no_match: Sequence[bool], answered_no_match: Sequence[bool]
) -> dict[str, int]:
    """Count the no-match outcomes; rates and intervals come from rate_with_ci (research D16).

    The keys are: correct (expected and answered no match), given (answered no match), expected
    (expected no match), wrongly_declined (answered no match but expected answerable), answerable
    (expected answerable), and attempted_answerable (expected answerable and not answered no match).
    """
    if len(expected_no_match) != len(answered_no_match):
        raise ValueError(
            f"length mismatch: {len(expected_no_match)} expected, {len(answered_no_match)} answered"
        )
    _require_non_empty(expected_no_match, "questions")
    for value in (*expected_no_match, *answered_no_match):
        if not isinstance(value, bool):
            raise ValueError(f"no-match flags must be booleans, got {value!r}")
    pairs = list(zip(expected_no_match, answered_no_match, strict=True))
    return {
        "correct": sum(1 for e, a in pairs if e and a),
        "given": sum(1 for _, a in pairs if a),
        "expected": sum(1 for e, _ in pairs if e),
        "wrongly_declined": sum(1 for e, a in pairs if a and not e),
        "answerable": sum(1 for e, _ in pairs if not e),
        "attempted_answerable": sum(1 for e, a in pairs if not e and not a),
    }


def rate_with_ci(successes: int, trials: int) -> dict[str, Any]:
    """Return a proportion with its 95% Clopper-Pearson interval (research D16).

    With trials of 0, rate, ci_low and ci_high are None, never 0, so a missing denominator stays
    visible.
    """
    if trials < 0:
        raise ValueError(f"trials must not be negative, got {trials}")
    if not 0 <= successes <= trials:
        raise ValueError(f"successes must be between 0 and {trials}, got {successes}")
    if trials == 0:
        return {"successes": 0, "trials": 0, "rate": None, "ci_low": None, "ci_high": None}
    ci_low, ci_high = clopper_pearson_ci(successes, trials)
    return {
        "successes": successes,
        "trials": trials,
        "rate": successes / trials,
        "ci_low": ci_low,
        "ci_high": ci_high,
    }


def answer_figures(
    expected: Sequence[frozenset[str] | None],
    cited: Sequence[tuple[str, ...]],
    answered: Sequence[bool],
) -> dict[str, int]:
    """Return the research D26 counts over answered questions.

    expected[i] is the frozenset of expected listing IDs, or None for a NO_MATCH question. cited[i]
    lists the cited IDs, with no duplicates. Only answered questions count. The keys are: answered
    (count); hits (answered questions citing at least one expected ID, where an answered NO_MATCH
    question is a miss); cited_outside_expected (sum of |cited - E|, with E empty for NO_MATCH);
    cited_outside_floor (sum of max(0, |cited| - |E|)); and expected_not_cited (sum of |E - cited|
    over answered answerable questions). Rates come from rate_with_ci.
    """
    if not len(expected) == len(cited) == len(answered):
        raise ValueError(
            f"length mismatch: {len(expected)} expected, {len(cited)} cited, "
            f"{len(answered)} answered"
        )
    _require_non_empty(expected, "questions")
    answered_count = hits = outside = floor = not_cited = 0
    for expected_ids, ids, was_answered in zip(expected, cited, answered, strict=True):
        if not was_answered:
            if ids:
                raise ValueError(f"an unanswered question cannot cite listings, got {ids}")
            continue
        if len(set(ids)) != len(ids):
            raise ValueError(f"duplicate cited IDs {ids}")
        if expected_ids is not None and not expected_ids:
            raise ValueError("an answerable question needs an expected ID; NO_MATCH is None")
        expected_set = frozenset() if expected_ids is None else frozenset(expected_ids)
        cited_set = frozenset(ids)
        answered_count += 1
        if expected_ids is not None and cited_set & expected_set:
            hits += 1
        outside += len(cited_set - expected_set)
        floor += max(0, len(ids) - len(expected_set))
        if expected_ids is not None:
            not_cited += len(expected_set - cited_set)
    return {
        "answered": answered_count,
        "hits": hits,
        "cited_outside_expected": outside,
        "cited_outside_floor": floor,
        "expected_not_cited": not_cited,
    }


def appendix_f(qrels: Mapping[str, Collection[str]]) -> tuple[float, float]:
    """Return (graph density, average query strength) for a query-to-document qrel matrix.

    Source: Weller et al., "On the Theoretical Limitations of Embedding-Based Retrieval",
    arXiv:2508.21038 v2, Appendix F (Metrics Measuring Qrel Graph Density), paraphrased.

    Both metrics use a graph whose nodes are queries. Two queries are joined when they share at
    least one relevant document, with the Jaccard similarity of their relevant sets as the edge
    weight (the paper gives Jaccard as its example weight).

    Graph density: 2|E| / (|V|(|V| - 1)), with V the queries and E the joined pairs.
    Average query strength: the mean over queries of the sum of each query's edge weights.

    Which nodes the density uses is not stated in the readable text: its paragraph ends
    mid-sentence in the HTML of v1 and v2. The query-node reading is chosen because it reproduces
    Table 2's LIMIT row exactly on the LIMIT-small qrels, checked by Claude on 14 December 2026:
    42,698 of 499,500 query pairs share a document, a density of 0.085481, and the strength is
    28.4653. A document-node reading gives 0.966184 on the same qrels. (LIMIT and LIMIT-small have
    the same 1,000 queries and relevant documents, so their query graphs are the same.)

    Raises ValueError for empty qrels, for a query with no relevant document (the caller must omit
    it, because a silent zero would lower the average), and for fewer than two queries, where the
    density is undefined.
    """
    _require_non_empty(qrels, "qrels")
    relevant = {query: frozenset(docs) for query, docs in qrels.items()}
    for query, docs in relevant.items():
        if not docs:
            raise ValueError(f"query {query} has no relevant document; omit it instead")
    if len(relevant) < 2:
        raise ValueError(f"graph density needs at least two queries, got {len(relevant)}")

    queries_by_document: dict[str, list[str]] = defaultdict(list)
    for query, docs in relevant.items():
        for doc in docs:
            queries_by_document[doc].append(query)
    edges = 0
    total = 0.0
    for query in sorted(relevant):
        docs = relevant[query]
        neighbours = {other for doc in docs for other in queries_by_document[doc] if other != query}
        edges += len(neighbours)
        for other in sorted(neighbours):
            total += len(docs & relevant[other]) / len(docs | relevant[other])
    n = len(relevant)
    # Each joined pair was counted from both ends, so ``edges`` is 2|E|.
    density = edges / (n * (n - 1))
    return density, total / n
