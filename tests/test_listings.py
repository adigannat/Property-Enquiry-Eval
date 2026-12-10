"""Checks for the listing reader and the listing text. None of them needs a database."""

import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from src.documents import listing_text
from src.listings import EXPECTED_KEYS, LISTINGS_PATH, MANIFEST_PATH, read_listings

# Rows L-0001 (rent) and L-0002 (sale), copied by hand from data/listings/listings.jsonl.
RENT_ROW: dict[str, Any] = {
    "listing_id": "L-0001",
    "listing_type": "rent",
    "community": "Jumeirah Lake Towers",
    "building": "Ulvane Residences",
    "property_type": "apartment",
    "bedrooms": 3,
    "price_aed": None,
    "annual_rent_aed": 190000,
    "size_sqft": 1570,
    "furnishing": "furnished",
    "amenities": [
        "balcony",
        "covered parking",
        "security",
        "jogging track",
        "library",
        "cinema room",
        "underfloor heating",
        "lift access",
    ],
    "description": (
        "Three-bedroom apartment in Ulvane Residences, Jumeirah Lake Towers. Features include "
        "private balcony, sheltered parking, 24-hour security, jogging track, reading room, "
        "cinema room, warm floors and lift access."
    ),
    "available_from": "2027-01-11",
    "status": "available",
    "stale": False,
    "invented": True,
}
SALE_ROW: dict[str, Any] = {
    "listing_id": "L-0002",
    "listing_type": "sale",
    "community": "Downtown Dubai",
    "building": "Maelford Lofts",
    "property_type": "apartment",
    "bedrooms": 3,
    "price_aed": 3710000,
    "annual_rent_aed": None,
    "size_sqft": 1820,
    "furnishing": "furnished",
    "amenities": [
        "balcony",
        "shared pool",
        "sea view",
        "concierge",
        "kitchen appliances",
        "security",
        "smart home system",
        "underfloor heating",
        "yoga deck",
    ],
    "description": (
        "Three-bedroom apartment in Maelford Lofts, Downtown Dubai. Features include balcony, "
        "communal swimming pool, sea view, concierge desk, kitchen appliances, security, smart "
        "home system, warm floors and outdoor yoga area."
    ),
    "available_from": "2027-05-04",
    "status": "available",
    "stale": False,
    "invented": True,
}
SALE_TEXT = (
    "Three-bedroom apartment in Maelford Lofts, Downtown Dubai. Features include balcony, "
    "communal swimming pool, sea view, concierge desk, kitchen appliances, security, smart home "
    "system, warm floors and outdoor yoga area. For sale. Furnished. Price: AED 3710000. "
    "1820 sq ft. Status: available."
)
RENT_TEXT = (
    "Three-bedroom apartment in Ulvane Residences, Jumeirah Lake Towers. Features include private "
    "balcony, sheltered parking, 24-hour security, jogging track, reading room, cinema room, warm "
    "floors and lift access. For rent. Furnished. Annual rent: AED 190000. 1570 sq ft. "
    "Status: available."
)
SCHEMA_PROPERTY_TYPES = ("apartment", "studio", "townhouse", "villa")
SCHEMA_FURNISHINGS = ("furnished", "part-furnished", "unfurnished")
SCHEMA_STATUSES = ("available", "sold", "let")


def _copy_with_manifest(tmp_path: Path, data: bytes) -> tuple[Path, Path]:
    """Write data to tmp_path with a manifest copy whose sha256 matches exactly that data."""
    listings = tmp_path / "listings.jsonl"
    listings.write_bytes(data)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["sha256"] = hashlib.sha256(data).hexdigest()
    manifest_copy = tmp_path / "MANIFEST.json"
    manifest_copy.write_text(json.dumps(manifest), encoding="utf-8")
    return listings, manifest_copy


def test_read_listings_returns_320_rows_in_id_order() -> None:
    rows = read_listings()
    assert len(rows) == 320
    assert [row["listing_id"] for row in rows] == [f"L-{number:04d}" for number in range(1, 321)]
    assert rows[0]["listing_id"] == "L-0001"
    assert rows[-1]["listing_id"] == "L-0320"


def test_expected_keys_are_the_sixteen_generator_keys_in_order() -> None:
    assert EXPECTED_KEYS == (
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


def test_one_changed_byte_fails_the_manifest_hash(tmp_path: Path) -> None:
    original = LISTINGS_PATH.read_bytes()
    changed = bytearray(original)
    position = original.index(b"L-0001") + len(b"L-000")  # the final digit of the first ID
    changed[position] = ord("2")
    assert sum(a != b for a, b in zip(original, changed, strict=True)) == 1
    listings = tmp_path / "listings.jsonl"
    listings.write_bytes(bytes(changed))
    with pytest.raises(ValueError, match="SHA-256"):
        read_listings(listings, MANIFEST_PATH)


def test_row_not_marked_invented_fails_even_with_a_matching_hash(tmp_path: Path) -> None:
    lines = LISTINGS_PATH.read_bytes().decode("utf-8").split("\n")
    first_row = json.loads(lines[1])
    assert first_row["listing_id"] == "L-0001"
    first_row["invented"] = False
    lines[1] = json.dumps(first_row, ensure_ascii=False)
    listings, manifest_copy = _copy_with_manifest(tmp_path, "\n".join(lines).encode("utf-8"))
    with pytest.raises(ValueError, match="L-0001"):
        read_listings(listings, manifest_copy)


def test_every_row_satisfies_each_schema_check() -> None:
    vocabulary = set(json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))["amenity_vocabulary"])
    for row in read_listings():
        listing_id = row["listing_id"]
        assert set(row) == set(EXPECTED_KEYS), listing_id
        # CHECK rules in src/db/schema.sql, mirrored one by one.
        assert row["listing_type"] in ("sale", "rent"), listing_id
        assert row["property_type"] in SCHEMA_PROPERTY_TYPES, listing_id
        assert 0 <= row["bedrooms"] <= 10, listing_id
        assert row["size_sqft"] > 0, listing_id
        assert row["furnishing"] in SCHEMA_FURNISHINGS, listing_id
        assert row["status"] in SCHEMA_STATUSES, listing_id
        assert row["invented"] is True, listing_id
        assert (row["listing_type"] == "sale") == (row["price_aed"] is not None), listing_id
        assert (row["listing_type"] == "rent") == (row["annual_rent_aed"] is not None), listing_id
        assert row["stale"] == (row["status"] != "available"), listing_id
        # Column types and NOT NULL columns.
        assert isinstance(row["bedrooms"], int), listing_id
        assert row["price_aed"] is None or isinstance(row["price_aed"], int), listing_id
        assert row["annual_rent_aed"] is None or isinstance(row["annual_rent_aed"], int), listing_id
        assert isinstance(row["amenities"], list), listing_id
        assert set(row["amenities"]) <= vocabulary, listing_id
        assert isinstance(row["description"], str) and row["description"], listing_id
        assert date.fromisoformat(row["available_from"]), listing_id


def test_listing_text_for_a_sale_row_is_exact() -> None:
    assert listing_text(SALE_ROW) == SALE_TEXT


def test_listing_text_for_a_rent_row_is_exact() -> None:
    assert listing_text(RENT_ROW) == RENT_TEXT


def test_listing_text_capitalises_only_the_first_letter_of_furnishing() -> None:
    row = {**RENT_ROW, "furnishing": "part-furnished"}
    assert listing_text(row) == RENT_TEXT.replace(". Furnished. ", ". Part-furnished. ")


def test_listing_text_has_no_none_and_repeats_exactly() -> None:
    rows = read_listings()
    texts = [listing_text(row) for row in rows]
    assert all("None" not in text for text in texts)
    assert all("  " not in text and not text.endswith(" ") for text in texts)
    assert all(
        text.endswith(f"Status: {row['status']}.") for text, row in zip(texts, rows, strict=True)
    )
    assert texts == [listing_text(row) for row in rows]
