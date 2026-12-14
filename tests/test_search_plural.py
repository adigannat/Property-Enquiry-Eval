"""Checks for the descriptive plural-only BM25 row, ``bm25-plural`` (research D22).

The listings are the committed invented ones. The searcher is built without a database: the only
call that needs one, ``load_buildings``, is replaced by a function that returns no buildings, and
the vector cache is a temporary file that does not exist. Nothing here touches TEI or Postgres.
"""

from typing import get_args

import pytest

from src.api.app import Configuration
from src.documents import listing_text
from src.embeddings import VectorCache
from src.listings import read_listings
from src.retrieval import bm25
from src.search import CONFIGURATIONS, DESCRIPTIVE_CONFIGURATIONS, Searcher


def test_the_plural_row_is_descriptive_and_not_one_of_the_four_scored_configurations() -> None:
    assert DESCRIPTIVE_CONFIGURATIONS == ("bm25-plural",)
    assert CONFIGURATIONS == ("bm25", "vector-1024", "vector-256", "parsed")
    assert "bm25-plural" not in CONFIGURATIONS


def test_the_api_request_model_does_not_expose_the_plural_row() -> None:
    assert "bm25-plural" not in get_args(Configuration)


def test_plural_folding_retrieves_a_singular_listing_for_a_plural_query_on_real_listings() -> None:
    rows = read_listings()
    plain = bm25.from_listings(rows)
    plural = bm25.from_listings(rows, tokenizer=bm25.tokenize_plural_folded)
    # No listing text contains the plural form, so plain BM25 has nothing to match.
    assert not any("balconies" in listing_text(row).lower() for row in rows)
    assert plain.search("balconies", 5) == []
    hits = plural.search("balconies", 5)
    assert hits, "the plural row should find listings whose text says balcony"
    by_id = {row["listing_id"]: row for row in rows}
    top_text = listing_text(by_id[hits[0][0]]).lower()
    assert "balcony" in top_text and "balconies" not in top_text


def test_a_two_document_fixture_shows_folding_on_both_sides_only_for_the_plural_row() -> None:
    docs = [
        ("L-FX-A", "Invented fixture: a balcony with a sea view."),
        ("L-FX-B", "Invented fixture: a garden and a pool."),
    ]
    plain = bm25.BM25(docs)
    plural = bm25.BM25(docs, tokenizer=bm25.tokenize_plural_folded)
    assert plain.search("balconies", 5) == []
    assert [doc_id for doc_id, _ in plural.search("balconies", 5)] == ["L-FX-A"]
    # A singular query already matches under plain BM25, so the plural row does not change it.
    assert [doc_id for doc_id, _ in plain.search("balcony", 5)] == ["L-FX-A"]
    assert [doc_id for doc_id, _ in plural.search("balcony", 5)] == ["L-FX-A"]


def test_searcher_dispatches_the_plural_row_and_rejects_unknown_names(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("src.search.load_buildings", lambda conn: ())
    searcher = Searcher(None, read_listings(), VectorCache(tmp_path / "absent.jsonl"), None)
    plural = searcher.retrieve("bm25-plural", "balconies", 5)
    assert plural.configuration == "bm25-plural"
    assert plural.ranked_ids == tuple(
        listing_id for listing_id, _ in searcher.bm25_plural.search("balconies", 5)
    )
    assert plural.ranked_ids, "the plural row should return listings for 'balconies'"
    assert searcher.retrieve("bm25", "balconies", 5).ranked_ids == ()
    with pytest.raises(ValueError, match="unknown configuration"):
        searcher.retrieve("bm25-plurals", "balconies", 5)
