"""Checks for the BM25 retriever. None of them needs a database."""

import math

import pytest

from src.listings import read_listings
from src.retrieval.bm25 import (
    BM25,
    fold_plural_token,
    from_listings,
    tokenize,
    tokenize_plural_folded,
)

# Hand reasoning for CORPUS: N = 3. Lengths: A = 3, B = 3, C = 1, so avgdl = 7 / 3.
# Document frequencies: sea = 2 (A, B), view = 2 (A, B), balcony = 1 (A), gym = 1 (C).
# With K1 = 1.2 and B = 0.75, the length factor for a document of length 3 is
# 1.2 * (1 - 0.75 + 0.75 * 3 / (7 / 3)), which is the same for A and B.
CORPUS = [("A", "sea view balcony"), ("B", "sea view sea"), ("C", "gym")]


def test_tokenizer_splits_on_punctuation_and_keeps_digits() -> None:
    assert tokenize("Maid's room, 2-bed!") == ["maid", "s", "room", "2", "bed"]


def test_tokenizer_folds_uppercase() -> None:
    assert tokenize("SEA View") == ["sea", "view"]


@pytest.mark.parametrize(
    ("docs", "kwargs"),
    [
        ([("A", "x"), ("A", "y")], {}),
        ([], {}),
        (CORPUS, {"k1": -0.1}),
        (CORPUS, {"b": -0.1}),
        (CORPUS, {"b": 1.1}),
    ],
)
def test_constructor_rejects_invalid_input(docs: list[tuple[str, str]], kwargs: dict) -> None:
    with pytest.raises(ValueError):
        BM25(docs, **kwargs)


def test_sea_on_document_a_matches_hand_arithmetic() -> None:
    # idf(sea) = ln(1 + (3 - 2 + 0.5) / (2 + 0.5)); tf = 1; dl = 3; avgdl = 7 / 3.
    expected = (
        math.log(1 + (3 - 2 + 0.5) / (2 + 0.5))
        * 1
        * (1.2 + 1)
        / (1 + 1.2 * (1 - 0.75 + 0.75 * 3 / (7 / 3)))
    )
    assert BM25(CORPUS).score("sea", "A") == pytest.approx(expected, abs=1e-9)


def test_balcony_on_document_a_matches_hand_arithmetic() -> None:
    # idf(balcony) = ln(1 + (3 - 1 + 0.5) / (1 + 0.5)); tf = 1; dl = 3; avgdl = 7 / 3.
    expected = (
        math.log(1 + (3 - 1 + 0.5) / (1 + 0.5))
        * 1
        * (1.2 + 1)
        / (1 + 1.2 * (1 - 0.75 + 0.75 * 3 / (7 / 3)))
    )
    assert BM25(CORPUS).score("balcony", "A") == pytest.approx(expected, abs=1e-9)


def test_sea_on_document_b_with_tf_two_matches_hand_arithmetic() -> None:
    # Same idf as "sea" on A; tf = 2; dl = 3; avgdl = 7 / 3.
    expected = (
        math.log(1 + (3 - 2 + 0.5) / (2 + 0.5))
        * 2
        * (1.2 + 1)
        / (2 + 1.2 * (1 - 0.75 + 0.75 * 3 / (7 / 3)))
    )
    assert BM25(CORPUS).score("sea", "B") == pytest.approx(expected, abs=1e-9)


def test_absent_term_adds_nothing() -> None:
    assert BM25(CORPUS).score("gym", "A") == 0.0


def test_repeated_query_terms_count_again() -> None:
    index = BM25(CORPUS)
    assert index.score("sea sea", "A") == pytest.approx(2 * index.score("sea", "A"), abs=1e-9)
    assert index.score("sea sea", "B") == pytest.approx(2 * index.score("sea", "B"), abs=1e-9)


def test_ties_are_broken_by_ascending_id() -> None:
    index = BM25([("X2", "same text"), ("X1", "same text")])
    hits = index.search("same", 5)
    assert [doc_id for doc_id, _ in hits] == ["X1", "X2"]
    assert hits[0][1] == hits[1][1]


def test_search_scores_have_at_most_six_decimal_places() -> None:
    for _, score in BM25(CORPUS).search("sea view balcony", 5):
        assert round(score, 6) == score


def test_order_of_documents_does_not_change_search() -> None:
    forward = BM25(CORPUS)
    backward = BM25(list(reversed(CORPUS)))
    for query in ["sea", "sea view", "gym", "view balcony sea"]:
        assert forward.search(query, 3) == backward.search(query, 3)


def test_k_larger_than_matches_returns_only_matches() -> None:
    # B has tf = 2 for "sea" and scores higher than A; C does not contain "sea".
    hits = BM25(CORPUS).search("sea", 10)
    assert [doc_id for doc_id, _ in hits] == ["B", "A"]


def test_unknown_term_returns_empty_list() -> None:
    assert BM25(CORPUS).search("pool", 5) == []


def test_query_without_tokens_returns_empty_list() -> None:
    assert BM25(CORPUS).search("!!!", 5) == []


def test_k_zero_raises() -> None:
    with pytest.raises(ValueError):
        BM25(CORPUS).search("sea", 0)


def test_real_listings_return_five_hits_and_repeat_identically() -> None:
    index = from_listings(read_listings())
    first = index.search("sea view balcony", 5)
    assert len(first) == 5
    assert index.search("sea view balcony", 5) == first
    assert first == from_listings(read_listings()).search("sea view balcony", 5)


def test_plural_folding_handles_regular_plurals_and_keeps_singular_s_words() -> None:
    assert fold_plural_token("wardrobes") == "wardrobe"
    assert fold_plural_token("views") == "view"
    assert fold_plural_token("pets") == "pet"
    assert fold_plural_token("facilities") == "facility"
    assert fold_plural_token("ranches") == "ranch"
    unchanged = ("access", "business", "fitness", "wellness", "status", "tennis", "mews", "yas")
    for token in unchanged:
        assert fold_plural_token(token) == token


def test_plural_folded_bm25_matches_wardrobe_against_wardrobes() -> None:
    docs = [("A", "built-in wardrobes"), ("B", "fitted wardrobe")]
    raw = BM25(docs).search("wardrobe", 5)
    folded = BM25(docs, tokenizer=tokenize_plural_folded).search("wardrobe", 5)
    assert [doc_id for doc_id, _ in raw] == ["B"]
    assert {doc_id for doc_id, _ in folded} == {"A", "B"}
