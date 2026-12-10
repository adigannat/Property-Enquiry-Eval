"""Parsed-filters retriever tests.

The tests without a database run as they are. The database test skips unless DATABASE_URL is set,
and a skip is reported as a skip, never as a pass. Expected values are written out by hand.
"""

import os
from typing import Any

import psycopg
import pytest

from src.db.load import load_listings
from src.listings import read_listings
from src.retrieval.parsed import build_sql, load_buildings, main, matches, retrieve
from src.retrieval.parser import Filters, parse

ROWS = {row["listing_id"]: row for row in read_listings()}
THREE_ROWS = [ROWS["L-0001"], ROWS["L-0002"], ROWS["L-0003"]]

ALL_FIELDS = Filters(
    listing_type="sale",
    property_types=("apartment", "villa"),
    communities=("Jumeirah Lake Towers",),
    buildings=("Ulvane Residences",),
    bedrooms_any=(2, 3),
    bedrooms_min=4,
    bedrooms_max=5,
    price_cap_aed=1_200_000,
    cap_field="price_aed",
    furnishing="unfurnished",
    amenities_required=("balcony",),
    amenities_excluded=("gym",),
    wants_available=True,
    unmapped=("a big kitchen",),
)

EXPECTED_ALL_FIELDS_SQL = (
    "SELECT listing_id FROM listings WHERE listing_type = %s AND property_type = ANY(%s) "
    "AND community = ANY(%s) AND lower(building) = ANY(%s) AND bedrooms = ANY(%s) "
    "AND bedrooms >= %s AND bedrooms <= %s AND price_aed <= %s AND furnishing = %s "
    "AND amenities @> %s::text[] AND NOT (amenities && %s::text[]) AND NOT stale "
    "ORDER BY listing_id"
)
EXPECTED_ALL_FIELDS_PARAMS: list[Any] = [
    "sale",
    ["apartment", "villa"],
    ["Jumeirah Lake Towers"],
    ["ulvane residences"],
    [2, 3],
    4,
    5,
    1_200_000,
    "unfurnished",
    ["balcony"],
    ["gym"],
]

# Each question has at least one predicate, so the database path is used.
DB_QUESTIONS = [
    "2-bed with gym but no balcony",
    "without a sea view",
    "no gym or shared pool",
    "Jumeira Village Circle rent 2 bed",
    "JVC",
    "the Marina",
    "JLT studio",
    "two bedroom apartment to buy",
    "3+ bedrooms",
    "at least 4 beds",
    "a studio or a one-bed",
    "under AED 90,000 a year",
    "below 1.2m to buy",
    "up to 2 million",
    "max 120k",
    "unfurnished",
    "part-furnished villa",
    "furnished townhouse with shared BBQ area",
    "still available? 1-bed with balcony",
    "Ulvane Residences",
    "less than 3 bedrooms in Mirdif",
    "up to 3 bedrooms with a balcony",
]


def test_build_sql_places_no_value_in_the_sql_text() -> None:
    sql, params = build_sql(ALL_FIELDS)
    values: list[Any] = []
    for param in params:
        values.extend(param if isinstance(param, list) else [param])
    for value in values:
        assert str(value) not in sql, value


def test_build_sql_parameter_count_matches_placeholders() -> None:
    sql, params = build_sql(ALL_FIELDS)
    assert sql.count("%s") == len(params)


def test_build_sql_has_the_expected_text_and_parameters_for_every_field() -> None:
    sql, params = build_sql(ALL_FIELDS)
    assert sql == EXPECTED_ALL_FIELDS_SQL
    assert params == EXPECTED_ALL_FIELDS_PARAMS


def test_build_sql_without_predicates_has_no_where_clause() -> None:
    sql, params = build_sql(Filters())
    assert sql == "SELECT listing_id FROM listings ORDER BY listing_id"
    assert params == []


def test_build_sql_uses_the_coalesced_cap_for_an_unknown_type() -> None:
    sql, params = build_sql(Filters(price_cap_aed=2_000_000, cap_field="either"))
    assert sql == (
        "SELECT listing_id FROM listings WHERE COALESCE(price_aed, annual_rent_aed) <= %s "
        "ORDER BY listing_id"
    )
    assert params == [2_000_000]


@pytest.mark.parametrize(
    ("filters", "expected_ids"),
    [
        pytest.param(
            Filters(listing_type="rent", bedrooms_any=(3,), communities=("Jumeirah Lake Towers",)),
            ["L-0001"],
            id="rent-three-beds-jlt",
        ),
        pytest.param(
            Filters(
                listing_type="sale",
                price_cap_aed=4_000_000,
                cap_field="price_aed",
                amenities_excluded=("gym",),
            ),
            ["L-0002"],
            id="sale-cap-and-no-gym",
        ),
        pytest.param(
            Filters(bedrooms_min=4, furnishing="unfurnished"),
            ["L-0003"],
            id="four-plus-unfurnished",
        ),
        pytest.param(
            Filters(bedrooms_max=3),
            ["L-0001", "L-0002"],
            id="at-most-three-bedrooms-drops-the-four-bed",
        ),
        pytest.param(
            Filters(amenities_required=("balcony", "covered parking")),
            ["L-0001"],
            id="two-amenities-required",
        ),
        pytest.param(
            Filters(amenities_excluded=("sea view",), furnishing="furnished"),
            ["L-0001"],
            id="sea-view-excluded-and-furnished",
        ),
        pytest.param(
            Filters(price_cap_aed=6_000_000, cap_field="either"),
            ["L-0001", "L-0002", "L-0003"],
            id="either-cap-takes-rent-when-no-price",
        ),
        pytest.param(
            Filters(price_cap_aed=4_000_000, cap_field="annual_rent_aed"),
            ["L-0001"],
            id="rent-cap-ignores-sale-rows",
        ),
        pytest.param(
            Filters(wants_available=True, buildings=("Brixholm Terraces",)),
            ["L-0003"],
            id="building-and-available",
        ),
    ],
)
def test_matches_agrees_with_hand_checked_results(
    filters: Filters, expected_ids: list[str]
) -> None:
    assert [row["listing_id"] for row in THREE_ROWS if matches(filters, row)] == expected_ids


def test_retrieve_without_a_predicate_falls_back_and_never_touches_the_connection() -> None:
    # The fallback path returns before any SQL runs, so no connection is needed.
    result = retrieve(None, "still available?", ())  # type: ignore[arg-type]
    assert result.listing_ids == ()
    assert result.fallback is True
    assert result.filters.wants_available is True


def test_main_without_database_url_prints_the_error_line_and_returns_two(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert main(["2-bed with gym"]) == 2
    err = capsys.readouterr().err
    assert "DATABASE_URL is not set" in err


@pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="DATABASE_URL is not set; database test skipped"
)
def test_database_ids_equal_python_matches_for_every_listed_question() -> None:
    url = os.environ["DATABASE_URL"]
    rows = read_listings()
    with psycopg.connect(url) as conn:
        load_listings(conn, rows)
        buildings = load_buildings(conn)
        for question in DB_QUESTIONS:
            filters = parse(question, buildings)
            result = retrieve(conn, question, buildings)
            assert result.fallback is False, question
            assert result.filters == filters, question
            expected = sorted(row["listing_id"] for row in rows if matches(filters, row))
            assert list(result.listing_ids) == expected, question
