"""Checks for the invented listings generator and the committed data it wrote."""

import hashlib
import json
import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from data.generate import main

REPO_ROOT = Path(__file__).resolve().parents[1]
COMMITTED_DIR = REPO_ROOT / "data" / "listings"
CONFIG = json.loads((REPO_ROOT / "data" / "generator_config.json").read_text(encoding="utf-8"))
EXPECTED_KEYS = [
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
]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _records(path: Path) -> list[dict]:
    text = path.read_bytes().decode("utf-8")
    return [json.loads(line) for line in text.splitlines()]


def _listing_rows(path: Path) -> list[dict]:
    return [record for record in _records(path) if "listing_id" in record]


def test_two_in_process_runs_are_byte_identical(tmp_path, capsys):
    first = tmp_path / "first"
    second = tmp_path / "second"
    assert main(["--out", str(first)]) == 0
    assert main(["--out", str(second)]) == 0
    capsys.readouterr()
    for name in ("listings.jsonl", "MANIFEST.json"):
        assert (first / name).read_bytes() == (second / name).read_bytes()
    for folder in (first, second):
        manifest = json.loads((folder / "MANIFEST.json").read_text(encoding="utf-8"))
        assert manifest["sha256"] == _sha256(folder / "listings.jsonl")


def test_subprocess_runs_with_different_hash_seeds_match(tmp_path):
    digests = []
    for hash_seed in ("1", "2"):
        out = tmp_path / f"hashseed-{hash_seed}"
        env = {**os.environ, "PYTHONHASHSEED": hash_seed}
        subprocess.run(
            [sys.executable, "-m", "data.generate", "--out", str(out)],
            cwd=REPO_ROOT,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        digests.append(_sha256(out / "listings.jsonl"))
    assert digests[0] == digests[1]


def test_committed_files_match_manifest_and_fresh_generation(tmp_path):
    committed_listings = COMMITTED_DIR / "listings.jsonl"
    committed_manifest = COMMITTED_DIR / "MANIFEST.json"
    manifest = json.loads(committed_manifest.read_text(encoding="utf-8"))
    assert manifest["sha256"] == _sha256(committed_listings)
    main(["--out", str(tmp_path)])
    assert (tmp_path / "listings.jsonl").read_bytes() == committed_listings.read_bytes()
    assert (tmp_path / "MANIFEST.json").read_bytes() == committed_manifest.read_bytes()


def test_row_count_and_ids_are_unique():
    rows = _listing_rows(COMMITTED_DIR / "listings.jsonl")
    assert len(rows) == 320
    ids = [row["listing_id"] for row in rows]
    assert len(set(ids)) == len(ids)


def test_stale_share_and_status_rules():
    rows = _listing_rows(COMMITTED_DIR / "listings.jsonl")
    stale_rows = [row for row in rows if row["stale"]]
    assert 0.15 <= len(stale_rows) / len(rows) <= 0.25
    for row in rows:
        assert row["status"] in {"available", "sold", "let"}
        assert row["stale"] == (row["status"] in {"sold", "let"})
        if row["status"] == "sold":
            assert row["listing_type"] == "sale"
        if row["status"] == "let":
            assert row["listing_type"] == "rent"


def test_invented_notice_and_flags():
    path = COMMITTED_DIR / "listings.jsonl"
    header = _records(path)[0]
    assert "listing_id" not in header
    assert header["invented"] is True
    assert "INVENTED" in header["notice"]
    assert header["rows"] == 320
    for row in _listing_rows(path):
        assert row["invented"] is True


def test_field_rules_hold():
    rows = _listing_rows(COMMITTED_DIR / "listings.jsonl")
    communities = {entry["name"]: entry for entry in CONFIG["communities"]}
    base = date.fromisoformat(CONFIG["base_date"])
    latest = base + timedelta(days=CONFIG["available_from_max_days"])
    buildings_by_name: dict[str, set[str]] = {}
    for row in rows:
        assert list(row) == EXPECTED_KEYS
        assert row["listing_type"] in CONFIG["listing_types"]
        assert row["furnishing"] in CONFIG["furnishing"]
        community = communities[row["community"]]
        property_type = row["property_type"]
        assert property_type in community["property_types"]
        low, high = CONFIG["property_types"][property_type]["bedrooms"]
        assert low <= row["bedrooms"] <= high
        assert (property_type == "studio") == (row["bedrooms"] == 0)
        ranges = CONFIG["ranges"][property_type][str(row["bedrooms"])]
        size_low, size_high = ranges["size_sqft"]
        assert isinstance(row["size_sqft"], int)
        assert size_low <= row["size_sqft"] <= size_high
        if row["listing_type"] == "sale":
            assert isinstance(row["price_aed"], int)
            assert row["annual_rent_aed"] is None
            price_low, price_high = ranges["price_aed"]
            assert price_low <= row["price_aed"] <= price_high
            assert row["price_aed"] % 5000 == 0
        else:
            assert row["price_aed"] is None
            assert isinstance(row["annual_rent_aed"], int)
            rent_low, rent_high = ranges["annual_rent_aed"]
            assert rent_low <= row["annual_rent_aed"] <= rent_high
            assert row["annual_rent_aed"] % 1000 == 0
        available = date.fromisoformat(row["available_from"])
        assert base <= available <= latest
        buildings_by_name.setdefault(row["building"], set()).add(row["community"])
    for building, names in buildings_by_name.items():
        assert len(names) == 1, building


def test_listings_file_has_no_carriage_returns():
    assert b"\r" not in (COMMITTED_DIR / "listings.jsonl").read_bytes()


AMENITIES = CONFIG["amenities"]
AMENITY_BY_NAME = {amenity["name"]: amenity for amenity in AMENITIES}


def _forms(amenity: dict) -> list[str]:
    return [amenity["name"], *amenity["description_aliases"]]


def test_amenity_config_is_consistent():
    assert 36 <= len(AMENITIES) <= 44
    names = [amenity["name"] for amenity in AMENITIES]
    assert len(set(names)) == len(names)
    aliases = []
    for amenity in AMENITIES:
        assert 2 <= len(amenity["description_aliases"]) <= 4
        aliases.extend(alias.lower() for alias in amenity["description_aliases"])
    assert len(set(aliases)) == len(aliases)
    for owner in AMENITIES:
        for other in AMENITIES:
            if other is owner:
                continue
            for form in _forms(owner):
                for alias in other["description_aliases"]:
                    assert form.lower() not in alias.lower(), (form, alias)


def test_listing_amenities_are_allowed_and_ordered():
    rows = _listing_rows(COMMITTED_DIR / "listings.jsonl")
    vocabulary = [amenity["name"] for amenity in AMENITIES]
    limits = CONFIG["amenities_per_listing"]
    for row in rows:
        names = row["amenities"]
        assert limits["min"] <= len(names) <= limits["max"]
        assert len(set(names)) == len(names)
        assert names == sorted(names, key=vocabulary.index)
        for name in names:
            amenity = AMENITY_BY_NAME[name]
            assert row["property_type"] in amenity["types"]
            assert row["bedrooms"] >= amenity.get("min_bedrooms", 0)


def test_descriptions_use_each_own_amenity_once_and_no_other_alias():
    rows = _listing_rows(COMMITTED_DIR / "listings.jsonl")
    for row in rows:
        text = row["description"].lower()
        own = row["amenities"]
        for amenity in AMENITIES:
            hits = [alias for alias in amenity["description_aliases"] if alias.lower() in text]
            if amenity["name"] in own:
                assert hits, (row["listing_id"], amenity["name"])
            else:
                assert not hits, (row["listing_id"], amenity["name"], hits)
        features = row["description"].split("Features include ")[1].rstrip(".")
        phrases = features.replace(" and ", ", ").split(", ")
        assert len(phrases) == len(own), row["listing_id"]
        for name in own:
            aliases = [alias.lower() for alias in AMENITY_BY_NAME[name]["description_aliases"]]
            matched = [phrase for phrase in phrases if phrase.lower() in aliases]
            assert len(matched) == 1, (row["listing_id"], name)


def test_manifest_vocabulary_and_aliases_equal_config():
    manifest = json.loads((COMMITTED_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    names = [amenity["name"] for amenity in AMENITIES]
    assert manifest["amenity_vocabulary"] == names
    assert list(manifest["description_aliases"]) == names
    assert manifest["description_aliases"] == {
        amenity["name"]: amenity["description_aliases"] for amenity in AMENITIES
    }
