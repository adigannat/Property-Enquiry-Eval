"""Vector retriever: exact cosine distance in pgvector over every listing, with no index (D1).

Distances are rounded to six decimal places before ranking, and ties go to ``listing_id`` (D5),
so the order does not depend on the last bits of a float. Both columns, 1,024 and 256 dimensions,
hold vectors of the same listing text (D6(a)).

Run ``python -m src.retrieval.vector "question"`` with DATABASE_URL and TEI_URL set to print the
top listings at both sizes.
"""

import argparse
import os
import sys
from collections.abc import Sequence

import psycopg

from src.embeddings import (
    FULL_DIM,
    SHORT_DIM,
    TeiClient,
    VectorCache,
    pgvector_literal,
    query_input,
    shorten,
)

COLUMNS: dict[int, str] = {FULL_DIM: "embedding", SHORT_DIM: "embedding_256"}


class MissingVectorsError(RuntimeError):
    """Some listings have no vector, so a vector search would silently skip them."""


def column_for(dim: int) -> str:
    try:
        return COLUMNS[dim]
    except KeyError:
        raise ValueError(f"no vector column for {dim} dimensions") from None


def distance_sql(dim: int) -> str:
    """The rounded cosine-distance expression for ``dim``, taking the query vector as one %s."""
    return f"round(({column_for(dim)} <=> %s::vector)::numeric, 6)"


def query_param(query_vector: Sequence[float], dim: int) -> str:
    """The query vector as a pgvector literal, shortened to ``dim`` values."""
    return pgvector_literal(shorten(query_vector, dim))


def require_vectors(conn: psycopg.Connection, dim: int) -> None:
    """Raise MissingVectorsError unless every listing has a vector in the column for ``dim``."""
    missing = conn.execute(
        f"SELECT count(*) FROM listings WHERE {column_for(dim)} IS NULL"
    ).fetchone()[0]
    if missing:
        raise MissingVectorsError(
            f"{missing} listings have no {dim}-dimension vector; run python -m src.db.load"
        )


def search_sql(dim: int) -> str:
    """The exact-search query: every row, ordered by rounded distance, then listing_id."""
    return (
        f"SELECT listing_id, {distance_sql(dim)} AS distance FROM listings "
        "ORDER BY distance, listing_id LIMIT %s"
    )


def search(
    conn: psycopg.Connection, query_vector: Sequence[float], k: int, dim: int = FULL_DIM
) -> list[tuple[str, float]]:
    """Return the top ``k`` (listing_id, cosine distance) pairs at ``dim`` dimensions."""
    if k < 1:
        raise ValueError("k must be at least 1")
    require_vectors(conn, dim)
    rows = conn.execute(search_sql(dim), (query_param(query_vector, dim), k)).fetchall()
    return [(str(listing_id), float(distance)) for listing_id, distance in rows]


def main(argv: list[str] | None = None) -> int:
    """Print the top listings for one question at 1,024 and 256 dimensions."""
    cli = argparse.ArgumentParser(description="Rank the invented listings by vector distance.")
    cli.add_argument("question")
    cli.add_argument("-k", type=int, default=5)
    args = cli.parse_args(argv)
    url = os.environ.get("DATABASE_URL")
    tei_url = os.environ.get("TEI_URL")
    if not url or not tei_url:
        print("DATABASE_URL and TEI_URL must be set; see .env.example", file=sys.stderr)
        return 2
    cache = VectorCache()
    client = TeiClient(tei_url)
    try:
        vector = cache.embed(query_input(args.question), client)
    finally:
        client.close()
    with psycopg.connect(url) as conn:
        for dim in (FULL_DIM, SHORT_DIM):
            print(f"{dim} dimensions:")
            for rank, (listing_id, distance) in enumerate(
                search(conn, vector, args.k, dim), start=1
            ):
                print(f"{rank}\t{listing_id}\t{distance:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
