"""Checks for the loader against a real PostgreSQL. They skip unless DATABASE_URL is set."""

import os
from collections.abc import Iterator

import psycopg
import pytest

from src.db.load import load_listings
from src.listings import read_listings

pytestmark = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="DATABASE_URL is not set"
)


@pytest.fixture
def loaded() -> Iterator[psycopg.Connection]:
    """A connection on which the listings have just been loaded, closed afterwards."""
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        assert load_listings(conn, read_listings()) == 320
        yield conn


def test_load_listings_gives_320_rows_with_64_stale(loaded: psycopg.Connection) -> None:
    total, stale = loaded.execute(
        "SELECT count(*), count(*) FILTER (WHERE stale) FROM listings"
    ).fetchone()
    assert total == 320
    assert stale == 64


def test_loading_twice_still_gives_320_rows(loaded: psycopg.Connection) -> None:
    assert load_listings(loaded, read_listings()) == 320
    total = loaded.execute("SELECT count(*) FROM listings").fetchone()[0]
    assert total == 320


def test_first_listing_amenities_keep_their_order(loaded: psycopg.Connection) -> None:
    amenities = loaded.execute(
        "SELECT amenities FROM listings WHERE listing_id = 'L-0001'"
    ).fetchone()[0]
    assert amenities == [
        "balcony",
        "covered parking",
        "security",
        "jogging track",
        "library",
        "cinema room",
        "underfloor heating",
        "lift access",
    ]


def test_amenities_gin_index_exists(loaded: psycopg.Connection) -> None:
    found = loaded.execute(
        "SELECT 1 FROM pg_indexes WHERE tablename = 'listings' "
        "AND indexname = 'listings_amenities_gin'"
    ).fetchone()
    assert found is not None


def test_pgvector_extension_is_version_0_8_7(loaded: psycopg.Connection) -> None:
    version = loaded.execute(
        "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
    ).fetchone()[0]
    assert version == "0.8.7"
