"""Load the invented listings into PostgreSQL.

Run from the repository root as ``python -m src.db.load`` with DATABASE_URL set. The database
password is read from the environment only and is never printed.
"""

import datetime
import os
import sys
from pathlib import Path
from typing import Any

import psycopg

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


def main(argv: list[str] | None = None) -> int:
    """Load the committed listings into the database named by DATABASE_URL and print the counts."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        print(
            "DATABASE_URL is not set; copy .env.example to .env and export it",
            file=sys.stderr,
        )
        return 2
    rows = read_listings()
    try:
        conn = psycopg.connect(url)
    except psycopg.Error:
        print("could not connect to the database named by DATABASE_URL", file=sys.stderr)
        return 1
    with conn:
        load_listings(conn, rows)
        total, stale = conn.execute(
            "SELECT count(*), count(*) FILTER (WHERE stale) FROM listings"
        ).fetchone()
    print(f"loaded {total} rows ({stale} stale)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
