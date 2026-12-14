"""Checks against the database: exact vector search, ranked parsed filters, the search layer and
the API. The module loads the listings and their vectors from the committed cache itself, because
other database tests reload the table without vectors. It never calls TEI. Without DATABASE_URL
the tests skip, and a skip is not a pass.
"""

import os

import psycopg
import pytest
from fastapi.testclient import TestClient

from src.api import app as api
from src.db.load import load_listings, load_vectors
from src.documents import listing_text
from src.embeddings import EmbeddingError, VectorCache, query_input
from src.listings import read_listings
from src.retrieval import vector
from src.retrieval.parsed import load_buildings, retrieve_ranked
from src.search import Searcher

pytestmark = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="DATABASE_URL is not set; database tests skipped"
)

ROWS = read_listings()
STALE_QUESTION = "Is the 2-bedroom apartment in Garroway Mews still available to rent?"


@pytest.fixture(scope="module")
def cache() -> VectorCache:
    return VectorCache()


@pytest.fixture(scope="module")
def conn(cache):
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as connection:
        assert load_listings(connection, ROWS) == len(ROWS)
        assert load_vectors(connection, ROWS, cache) == len(ROWS)
        yield connection


@pytest.fixture(scope="module")
def searcher(conn, cache) -> Searcher:
    return Searcher(conn, ROWS, cache, None)


def test_every_listing_has_both_vectors(conn) -> None:
    total, full, short = conn.execute(
        "SELECT count(*), count(embedding), count(embedding_256) FROM listings"
    ).fetchone()
    assert (total, full, short) == (len(ROWS), len(ROWS), len(ROWS))


def test_load_vectors_refuses_a_listing_with_no_cached_vector(conn, tmp_path) -> None:
    with pytest.raises(EmbeddingError, match="no cached vector"):
        load_vectors(conn, ROWS[:1], VectorCache(tmp_path / "empty.jsonl"))


@pytest.mark.parametrize("dim", [1024, 256])
def test_vector_search_is_an_exact_sequential_scan(conn, cache, dim) -> None:
    query = cache.get(listing_text(ROWS[0]))
    plan = conn.execute(
        "EXPLAIN " + vector.search_sql(dim), (vector.query_param(query, dim), 5)
    ).fetchall()
    text = "\n".join(row[0] for row in plan)
    assert "Seq Scan on listings" in text
    assert "Index" not in text


@pytest.mark.parametrize("dim", [1024, 256])
def test_a_listing_text_finds_its_own_listing_first(conn, cache, dim) -> None:
    for row in ROWS[:5]:
        hits = vector.search(conn, cache.get(listing_text(row)), 1, dim)
        assert hits[0][0] == row["listing_id"]


def test_parsed_ranks_a_let_match_after_the_available_ones(conn, cache) -> None:
    # L-0029 is the only 2-bedroom apartment for rent in Garroway Mews, and it is let.
    result = retrieve_ranked(
        conn, STALE_QUESTION, load_buildings(conn), cache.get(query_input(STALE_QUESTION))
    )
    assert result.filters.wants_available is True
    assert result.listing_ids == ("L-0029",)


def test_the_answer_names_the_let_listing(searcher) -> None:
    _, answer = searcher.ask(STALE_QUESTION)
    assert answer.no_match is True
    assert answer.stale_mentions == ("L-0029",)
    assert "L-0029, the 2-bedroom apartment in Garroway Mews, has been let." in answer.text


def test_bm25_needs_no_vector_and_an_uncached_vector_question_fails_loudly(searcher) -> None:
    retrieval, _ = searcher.ask("never cached studio question", configuration="bm25")
    assert len(retrieval.ranked_ids) == 5
    with pytest.raises(EmbeddingError):
        searcher.ask("never cached studio question", configuration="vector-1024")


@pytest.fixture
def client(searcher):
    api.state.searcher = searcher
    try:
        yield TestClient(api.app)
    finally:
        api.state.searcher = None


def test_ask_returns_the_answer_with_its_citations_and_notice(client) -> None:
    response = client.post("/ask", json={"question": STALE_QUESTION})
    assert response.status_code == 200
    body = response.json()
    assert body["no_match"] is True
    assert body["stale_mentions"] == ["L-0029"]
    assert body["configuration"] == "parsed"
    assert body["cited_set_rule"] == "verified"
    assert "invented" in body["notice"]


def test_ask_rejects_bad_input_and_fails_loudly_without_tei(client) -> None:
    assert client.post("/ask", json={"question": ""}).status_code == 422
    assert client.post("/ask", json={"question": "x", "configuration": "best"}).status_code == 422
    assert client.post("/ask", json={"question": "never cached question"}).status_code == 503


def test_health_is_503_when_tei_is_absent(client) -> None:
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["detail"]["tei"] is False
