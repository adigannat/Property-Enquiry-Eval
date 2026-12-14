"""The four scored configurations behind one interface, and the answer step on top (plan section 4).

- ``bm25``: Okapi BM25 over the listing text (research D3, D22).
- ``vector-1024`` and ``vector-256``: exact cosine distance in pgvector (D1, D6(a)).
- ``parsed``: exact predicates from the rule parser, ranked by vector similarity at 1,024
  dimensions, with the vector fallback when no predicate is parsed (plan section 1).
- ``bm25-plural``: the same BM25 with plural-only folding on listings and queries (research D22).
  It is a descriptive row outside the Holm family and is not one of the four scored configurations.

Every configuration's answer goes through the same parsed-predicate verification and template, so
configurations differ only in which listings they put in the top k.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import psycopg

from src.answer.template import CITED_SET_RULE, Answer, compose
from src.embeddings import FULL_DIM, SHORT_DIM, TeiClient, Vector, VectorCache, query_input
from src.retrieval import bm25, vector
from src.retrieval.parsed import load_buildings, retrieve_ranked
from src.retrieval.parser import Filters, parse

CONFIGURATIONS = ("bm25", "vector-1024", "vector-256", "parsed")
# Descriptive rows run beside the four scored configurations, outside the Holm family
# (research D22).
# The API does not expose them: its request model accepts only the four scored names.
DESCRIPTIVE_CONFIGURATIONS = ("bm25-plural",)
PRODUCT_CONFIGURATION = "parsed"
DEFAULT_K = 5


@dataclass(frozen=True)
class Retrieval:
    configuration: str
    ranked_ids: tuple[str, ...]
    filters: Filters
    fallback: bool


class Searcher:
    """Holds what every configuration needs: the listings, a connection, BM25 and the vectors.

    Query vectors come from the cache, or from TEI when a client is given. A searcher never writes
    the cache file; new query vectors stay in memory.
    """

    def __init__(
        self,
        conn: psycopg.Connection,
        listings: Sequence[Mapping[str, Any]],
        cache: VectorCache,
        client: TeiClient | None,
    ) -> None:
        self.conn = conn
        self.listings = {row["listing_id"]: row for row in listings}
        self.cache = cache
        self.client = client
        self.bm25 = bm25.from_listings([dict(row) for row in listings])
        self.bm25_plural = bm25.from_listings(
            [dict(row) for row in listings], tokenizer=bm25.tokenize_plural_folded
        )
        self.buildings = load_buildings(conn)

    def query_vector(self, question: str) -> Vector:
        return self.cache.embed(query_input(question), self.client)

    def retrieve(self, configuration: str, question: str, k: int = DEFAULT_K) -> Retrieval:
        """The configuration's top ``k`` listing IDs, with the question's parsed filters."""
        if k < 1:
            raise ValueError("k must be at least 1")
        filters = parse(question, self.buildings)
        fallback = False
        if configuration == "bm25":
            ranked = [listing_id for listing_id, _ in self.bm25.search(question, k)]
        elif configuration == "bm25-plural":
            ranked = [listing_id for listing_id, _ in self.bm25_plural.search(question, k)]
        elif configuration in ("vector-1024", "vector-256"):
            dim = FULL_DIM if configuration == "vector-1024" else SHORT_DIM
            hits = vector.search(self.conn, self.query_vector(question), k, dim)
            ranked = [listing_id for listing_id, _ in hits]
        elif configuration == "parsed":
            result = retrieve_ranked(
                self.conn, question, self.buildings, self.query_vector(question)
            )
            ranked = list(result.listing_ids[:k])
            fallback = result.fallback
        else:
            raise ValueError(f"unknown configuration {configuration!r}")
        return Retrieval(configuration, tuple(ranked), filters, fallback)

    def ask(
        self,
        question: str,
        configuration: str = PRODUCT_CONFIGURATION,
        k: int = DEFAULT_K,
        rule: str = CITED_SET_RULE,
    ) -> tuple[Retrieval, Answer]:
        """Retrieve with one configuration and compose the template answer."""
        retrieval = self.retrieve(configuration, question, k)
        answer = compose(
            question, configuration, retrieval.ranked_ids, retrieval.filters, self.listings, rule
        )
        return retrieval, answer
