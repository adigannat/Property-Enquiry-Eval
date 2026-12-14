"""Checks for the template answer and the parameter-free no-match decision.

Every listing here is invented. The expected sentences were written by hand from the stored fields
in data/listings/listings.jsonl.
"""

import pytest

from src.answer.no_match import is_no_match, is_verified, stale_matches, verified_ids
from src.answer.template import CITE_CAP, compose, listing_sentence, stated_values
from src.listings import read_listings
from src.retrieval.parser import Filters

ROWS = {row["listing_id"]: row for row in read_listings()}
THREE_BED_TOWNHOUSE = Filters(property_types=("townhouse",), bedrooms_any=(3,))


def test_listing_sentence_states_the_stored_fields() -> None:
    assert listing_sentence(ROWS["L-0001"]) == (
        "L-0001: 3-bedroom apartment in Ulvane Residences, Jumeirah Lake Towers, "
        "for rent at AED 190,000 a year, furnished, 1,570 sq ft, available."
    )


def test_studio_sentence_has_no_bedroom_count() -> None:
    assert listing_sentence(ROWS["L-0024"]).startswith("L-0024: studio in Jorvane Lofts, ")


def test_verified_rule_cites_only_listings_that_meet_the_predicates() -> None:
    # L-0099 is a 4-bedroom townhouse and L-0005 a 3-bedroom one, both in Maelford, both available.
    answer = compose("q", "bm25", ["L-0099", "L-0005"], THREE_BED_TOWNHOUSE, ROWS)
    assert answer.no_match is False
    assert answer.cited_ids == ("L-0005",)
    assert answer.text.splitlines()[0] == "1 available listing matches:"


def test_top_k_available_rule_cites_every_available_retrieved_listing() -> None:
    answer = compose(
        "q", "bm25", ["L-0099", "L-0005"], THREE_BED_TOWNHOUSE, ROWS, rule="top_k_available"
    )
    assert answer.cited_ids == ("L-0099", "L-0005")
    assert answer.text.splitlines()[0] == (
        "The closest available listings; 1 of 2 meet every requirement I could read:"
    )


def test_no_match_names_a_sold_listing_that_meets_the_predicates() -> None:
    # In Tirnova Quarter, L-0203 is a sold 3-bedroom apartment and L-0017 an available 1-bedroom.
    filters = Filters(buildings=("Tirnova Quarter",), bedrooms_any=(3,), wants_available=True)
    answer = compose("q", "parsed", ["L-0017", "L-0203"], filters, ROWS)
    assert answer.no_match is True
    assert answer.citations == ()
    assert answer.stale_mentions == ("L-0203",)
    assert answer.text == (
        "No available listing matches this enquiry.\n"
        "L-0203, the 3-bedroom apartment in Tirnova Quarter, has been sold."
    )


def test_a_stale_listing_is_never_cited_even_when_availability_is_not_asked() -> None:
    filters = Filters(buildings=("Tirnova Quarter",))
    answer = compose("q", "parsed", ["L-0203", "L-0017"], filters, ROWS)
    assert answer.cited_ids == ("L-0017",)


def test_with_no_predicate_every_available_listing_counts_and_the_answer_says_so() -> None:
    answer = compose("q", "vector-1024", ["L-0203", "L-0017", "L-0001"], Filters(), ROWS)
    assert answer.no_match is False
    assert answer.cited_ids == ("L-0017", "L-0001")
    assert answer.text.startswith("I could not read a specific requirement")
    assert answer.predicates_parsed is False


def test_with_no_predicate_and_only_stale_listings_the_answer_is_no_match_naming_none() -> None:
    answer = compose("q", "vector-1024", ["L-0203"], Filters(), ROWS)
    assert answer.no_match is True
    assert answer.stale_mentions == ()


def test_unmapped_phrases_are_named_in_the_answer() -> None:
    filters = Filters(bedrooms_any=(3,), unmapped=("a big kitchen",))
    answer = compose("q", "parsed", ["L-0001"], filters, ROWS)
    assert answer.text.splitlines()[0] == (
        "1 available listing meets every requirement I could check:"
    )
    assert answer.text.splitlines()[-1] == 'I could not check: "a big kitchen".'
    assert answer.unchecked_phrases == ("a big kitchen",)


def test_unchecked_phrase_plural_header_does_not_claim_a_match() -> None:
    filters = Filters(property_types=("townhouse",), unmapped=("a big kitchen",))
    answer = compose("q", "parsed", ["L-0099", "L-0005"], filters, ROWS)
    assert answer.cited_ids == ("L-0099", "L-0005")
    assert answer.text.splitlines()[0] == (
        "2 available listings meet every requirement I could check:"
    )


def test_citations_are_capped() -> None:
    studios = [
        listing_id
        for listing_id, row in ROWS.items()
        if row["property_type"] == "studio" and not row["stale"]
    ][:7]
    answer = compose("q", "bm25", studios, Filters(property_types=("studio",)), ROWS)
    assert len(answer.citations) == CITE_CAP == 5
    assert answer.cited_ids == tuple(studios[:5])


def test_every_stated_value_equals_the_stored_value() -> None:
    answer = compose("q", "bm25", ["L-0001", "L-0005"], Filters(), ROWS)
    for citation in answer.citations:
        row = ROWS[citation.listing_id]
        assert all(row[field] == value for field, value in citation.stated)
        assert dict(citation.stated) == dict(stated_values(row))


def test_unknown_rule_and_unknown_listing_raise() -> None:
    with pytest.raises(ValueError, match="cited-set rule"):
        compose("q", "bm25", ["L-0001"], Filters(), ROWS, rule="all")
    with pytest.raises(KeyError, match="L-9999"):
        compose("q", "bm25", ["L-9999"], Filters(), ROWS)


def test_no_match_helpers_agree() -> None:
    ranked = ["L-0099", "L-0005"]
    assert verified_ids(ranked, THREE_BED_TOWNHOUSE, ROWS) == ["L-0005"]
    assert is_no_match(ranked, THREE_BED_TOWNHOUSE, ROWS) is False
    assert is_no_match(["L-0099"], THREE_BED_TOWNHOUSE, ROWS) is True
    assert is_verified(ROWS["L-0203"], Filters()) is False
    assert stale_matches(["L-0203"], Filters(), ROWS) == []
