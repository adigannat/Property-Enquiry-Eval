"""Load the invented listings, and their cached vectors, into PostgreSQL.

Run from the repository root as ``python -m src.db.load`` with DATABASE_URL set. The database
password is read from the environment only and is never printed. Vectors come from the committed
cache, ``eval/cache/vectors.jsonl``; ``python -m eval.tei_gate`` builds it once the serving
checks pass.
"""

import argparse
import datetime
import os
import sys
from pathlib import Path
from typing import Any

import psycopg

from src.documents import listing_text
from src.embeddings import SHORT_DIM, VectorCache, pgvector_literal, shorten
from src.listings import read_listings

SCHEMA_PATH = Path(__file__).with_name("schema.sql")
COLUMNS: tuple[str, ...] = (
    "listing_id",
    "listing_type",
    "community",
    "building",
    "property_type",
    "bedrooms",
    "price_aed",
    "annual_rent_aed",
    "size_sqft",
    "furnishing",
    "amenities",
    "description",
    "available_from",
    "status",
    "stale",
    "invented",
)
INSERT_SQL = (
    f"INSERT INTO listings ({', '.join(COLUMNS)}) VALUES ({', '.join(['%s'] * len(COLUMNS))})"
)


def apply_schema(conn: psycopg.Connection) -> None:
    """Run schema.sql on the connection. The caller decides when to commit."""
    conn.execute(SCHEMA_PATH.read_text(encoding="utf-8"))


def load_listings(conn: psycopg.Connection, rows: list[dict[str, Any]]) -> int:
    """Apply the schema, replace every row in one transaction and return the number loaded.

    The transaction commits when this call is the outermost transaction on the connection.
    """
    params = [
        (
            row["listing_id"],
            row["listing_type"],
            row["community"],
            row["building"],
            row["property_type"],
            row["bedrooms"],
            row["price_aed"],
            row["annual_rent_aed"],
            row["size_sqft"],
            row["furnishing"],
            row["amenities"],
            row["description"],
            datetime.date.fromisoformat(row["available_from"]),
            row["status"],
            row["stale"],
            row["invented"],
        )
        for row in rows
    ]
    with conn.transaction():
        apply_schema(conn)
        with conn.cursor() as cursor:
            cursor.execute("TRUNCATE listings")
            cursor.executemany(INSERT_SQL, params)
    return len(rows)


def load_vectors(conn: psycopg.Connection, rows: list[dict[str, Any]], cache: VectorCache) -> int:
    """Set both vector columns of every listing from the cache, in one transaction.

    Raises EmbeddingError if any listing's text has no cached vector: a partly embedded table
    would make vector search silently skip listings.
    """
    params = []
    for row in rows:
        vector = cache.get(listing_text(row))
        params.append(
            (
                pgvector_literal(vector),
                pgvector_literal(shorten(vector, SHORT_DIM)),
                row["listing_id"],
            )
        )
    with conn.transaction(), conn.cursor() as cursor:
        cursor.executemany(
            "UPDATE listings SET embedding = %s::vector, embedding_256 = %s::vector "
            "WHERE listing_id = %s",
            params,
        )
    return len(params)


def main(argv: list[str] | None = None) -> int:
    """Load the committed listings and their cached vectors into the database named by
    DATABASE_URL, and print the counts. ``--no-vectors`` loads the listings only."""
    cli = argparse.ArgumentParser(description="Load the invented listings into PostgreSQL.")
    cli.add_argument(
        "--no-vectors", action="store_true", help="load listings without their cached vectors"
    )
    args = cli.parse_args(argv)
    url = os.environ.get("DATABASE_URL")
    if not url:
        print(
            "DATABASE_URL is not set; copy .env.example to .env and export it",
            file=sys.stderr,
        )
        return 2
    rows = read_listings()
    cache = None if args.no_vectors else VectorCache()
    try:
        conn = psycopg.connect(url)
    except psycopg.Error:
        print("could not connect to the database named by DATABASE_URL", file=sys.stderr)
        return 1
    with conn:
        load_listings(conn, rows)
        if cache is not None:
            load_vectors(conn, rows, cache)
        total, stale, embedded = conn.execute(
            "SELECT count(*), count(*) FILTER (WHERE stale), count(embedding) FROM listings"
        ).fetchone()
    print(f"loaded {total} rows ({stale} stale, {embedded} with vectors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
