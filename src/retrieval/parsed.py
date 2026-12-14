"""Parsed-filters retriever: exact SQL predicates from the rule parser, with a Python twin.

``build_sql`` turns a ``Filters`` value into one parameterised query. ``matches`` applies the same
predicates to a row in Python and is the test oracle. Building names are a predicate here as well as
in the parser; plan section 1's list does not include them, because direct look-up questions name a
building.

Run ``python -m src.retrieval.parsed "question"`` with DATABASE_URL set to print the parsed filters
and the passing listing IDs.
"""

import argparse
import os
import sys
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Any

import psycopg

from src.embeddings import FULL_DIM
from src.retrieval import vector
from src.retrieval.parser import Filters, parse
from src.retrieval.vector import distance_sql, query_param

# Large enough to return every listing from the vector fallback.
ALL_LISTINGS = 100_000

_CAP_COLUMNS: dict[str, str] = {
    "price_aed": "price_aed",
    "annual_rent_aed": "annual_rent_aed",
    "either": "COALESCE(price_aed, annual_rent_aed)",
}


@dataclass(frozen=True)
class ParsedResult:
    """Passing listing IDs in order, the parsed filters, and whether the fallback was used."""

    listing_ids: tuple[str, ...]
    filters: Filters
    fallback: bool


def build_sql(
    filters: Filters, rank_vector: Sequence[float] | None = None
) -> tuple[str, list[Any]]:
    """Return the query and its parameters. Values only ever travel as %s parameters.

    With ``rank_vector``, passing listings are ranked by rounded cosine distance at 1,024
    dimensions, ties to listing_id (plan section 1, research D5). Without it they are ordered by
    listing_id, which ``retrieve`` uses for predicate-only checks and is not a ranking.
    """
    clauses: list[str] = []
    params: list[Any] = []
    if filters.listing_type is not None:
        clauses.append("listing_type = %s")
        params.append(filters.listing_type)
    if filters.property_types:
        clauses.append("property_type = ANY(%s)")
        params.append(list(filters.property_types))
    if filters.communities:
        clauses.append("community = ANY(%s)")
        params.append(list(filters.communities))
    if filters.buildings:
        clauses.append("lower(building) = ANY(%s)")
        params.append([name.lower() for name in filters.buildings])
    if filters.bedrooms_any:
        clauses.append("bedrooms = ANY(%s)")
        params.append(list(filters.bedrooms_any))
    if filters.bedrooms_min is not None:
        clauses.append("bedrooms >= %s")
        params.append(filters.bedrooms_min)
    if filters.bedrooms_max is not None:
        clauses.append("bedrooms <= %s")
        params.append(filters.bedrooms_max)
    if filters.price_cap_aed is not None:
        if filters.cap_field not in _CAP_COLUMNS:
            raise ValueError(f"unknown cap_field {filters.cap_field!r}")
        clauses.append(f"{_CAP_COLUMNS[filters.cap_field]} <= %s")
        params.append(filters.price_cap_aed)
    if filters.furnishing is not None:
        clauses.append("furnishing = %s")
        params.append(filters.furnishing)
    if filters.amenities_required:
        clauses.append("amenities @> %s::text[]")
        params.append(list(filters.amenities_required))
    if filters.amenities_excluded:
        clauses.append("NOT (amenities && %s::text[])")
        params.append(list(filters.amenities_excluded))
    if filters.wants_available:
        clauses.append("NOT stale")
    sql = "SELECT listing_id FROM listings"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    if rank_vector is None:
        sql += " ORDER BY listing_id"
    else:
        # Available listings rank before sold and let ones, then by similarity (plan section 1).
        sql += f" ORDER BY stale, {distance_sql(FULL_DIM)}, listing_id"
        params.append(query_param(rank_vector, FULL_DIM))
    return sql, params


def _cap_value(row: dict[str, Any], cap_field: str | None) -> int | None:
    if cap_field == "price_aed":
        return row["price_aed"]
    if cap_field == "annual_rent_aed":
        return row["annual_rent_aed"]
    if cap_field == "either":
        price = row["price_aed"]
        return price if price is not None else row["annual_rent_aed"]
    raise ValueError(f"unknown cap_field {cap_field!r}")


def matches(filters: Filters, row: dict[str, Any]) -> bool:
    """Apply the same predicates as ``build_sql`` to one listing row."""
    if filters.listing_type is not None and row["listing_type"] != filters.listing_type:
        return False
    if filters.property_types and row["property_type"] not in filters.property_types:
        return False
    if filters.communities and row["community"] not in filters.communities:
        return False
    if filters.buildings and row["building"].lower() not in {
        name.lower() for name in filters.buildings
    }:
        return False
    if filters.bedrooms_any and row["bedrooms"] not in filters.bedrooms_any:
        return False
    if filters.bedrooms_min is not None and row["bedrooms"] < filters.bedrooms_min:
        return False
    if filters.bedrooms_max is not None and row["bedrooms"] > filters.bedrooms_max:
        return False
    if filters.price_cap_aed is not None:
        value = _cap_value(row, filters.cap_field)
        if value is None or value > filters.price_cap_aed:
            return False
    if filters.furnishing is not None and row["furnishing"] != filters.furnishing:
        return False
    amenities = set(row["amenities"])
    if not set(filters.amenities_required) <= amenities:
        return False
    if amenities & set(filters.amenities_excluded):
        return False
    return not (filters.wants_available and row["stale"])


def retrieve(conn: psycopg.Connection, question: str, buildings: Sequence[str]) -> ParsedResult:
    """Parse the question and return every passing listing ID in order.

    With no predicate, return no IDs and set ``fallback``; ``retrieve_ranked`` runs the vector
    fallback. This form orders by listing_id and serves predicate-only checks.
    """
    filters = parse(question, buildings)
    if not filters.has_predicates:
        return ParsedResult((), filters, fallback=True)
    sql, params = build_sql(filters)
    rows = conn.execute(sql, params).fetchall()
    return ParsedResult(tuple(str(row[0]) for row in rows), filters, fallback=False)


def retrieve_ranked(
    conn: psycopg.Connection,
    question: str,
    buildings: Sequence[str],
    query_vector: Sequence[float],
) -> ParsedResult:
    """Parse the question and return every passing listing ID, ranked by vector similarity.

    Availability is a ranking tier here, not a filter: every listing that meets the other
    predicates is returned, available ones first, so a sold or let match can still be named when
    no available one exists ("Is it still available?"). With at least k available matches the
    top k is the same as with the filter. The answer step never cites a sold or let listing.

    With no predicate, return the vector retriever's ranking of every listing at 1,024
    dimensions and set ``fallback`` (plan section 1). Raises MissingVectorsError if any listing
    has no vector. The caller cuts the list to k.
    """
    filters = parse(question, buildings)
    if not filters.has_predicates:
        ranked = vector.search(conn, query_vector, k=ALL_LISTINGS, dim=FULL_DIM)
        return ParsedResult(tuple(listing_id for listing_id, _ in ranked), filters, fallback=True)
    vector.require_vectors(conn, FULL_DIM)
    sql, params = build_sql(replace(filters, wants_available=False), rank_vector=query_vector)
    rows = conn.execute(sql, params).fetchall()
    return ParsedResult(tuple(str(row[0]) for row in rows), filters, fallback=False)


def load_buildings(conn: psycopg.Connection) -> tuple[str, ...]:
    """Return the distinct building names in the listings table, sorted."""
    rows = conn.execute("SELECT DISTINCT building FROM listings ORDER BY building").fetchall()
    return tuple(str(row[0]) for row in rows)


def main(argv: list[str] | None = None) -> int:
    """Print the parsed filters and the passing listing IDs for one question."""
    cli = argparse.ArgumentParser(description="Parse one question and list the passing listings.")
    cli.add_argument("question")
    args = cli.parse_args(argv)
    url = os.environ.get("DATABASE_URL")
    if not url:
        print(
            "DATABASE_URL is not set; copy .env.example to .env and export it",
            file=sys.stderr,
        )
        return 2
    try:
        conn = psycopg.connect(url)
    except psycopg.Error:
        print("could not connect to the database named by DATABASE_URL", file=sys.stderr)
        return 1
    with conn:
        result = retrieve(conn, args.question, load_buildings(conn))
    print(f"filters: {result.filters}")
    print(f"fallback: {result.fallback}")
    print(f"passing ({len(result.listing_ids)}): {' '.join(result.listing_ids)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
