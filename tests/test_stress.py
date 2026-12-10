"""Checks for the stress-slice generator and the committed slice it wrote.

The expected sets below are recomputed here from the listings file, by a plain scan that does not
call the generator. The slice is generated from templates and labelled as such.
"""

import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
STRESS_DIR = REPO_ROOT / "data" / "stress"
LISTINGS_DIR = REPO_ROOT / "data" / "listings"
LISTINGS_PATH = LISTINGS_DIR / "listings.jsonl"
LISTINGS_MANIFEST = json.loads((LISTINGS_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
TEMPLATES = json.loads((STRESS_DIR / "templates.json").read_text(encoding="utf-8"))
ALIASES = json.loads((STRESS_DIR / "query_aliases.json").read_text(encoding="utf-8"))["aliases"]
CANONICAL = LISTINGS_MANIFEST["amenity_vocabulary"]
DESCRIPTION_ALIASES = LISTINGS_MANIFEST["description_aliases"]
LABEL = "generated from templates; invented"
CSV_NAME = "stress_slice.csv"
MANIFEST_NAME = "MANIFEST.json"


def read_listings() -> list[dict]:
    lines = LISTINGS_PATH.read_bytes().decode("utf-8").split("\n")
    return [json.loads(line) for line in lines[1:] if line.strip()]


def read_rows(directory: Path = STRESS_DIR) -> list[dict]:
    with (directory / CSV_NAME).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def has_phrase(phrase: str, text: str) -> bool:
    """True when the phrase occurs in the text as whole words, ignoring case."""
    pattern = r"(?<![a-z0-9])" + re.escape(phrase.casefold()) + r"(?![a-z0-9])"
    return re.search(pattern, text.casefold()) is not None


def run_generator(out_dir: Path, hash_seed: str | None = None) -> None:
    env = dict(os.environ)
    if hash_seed is not None:
        env["PYTHONHASHSEED"] = hash_seed
    subprocess.run(
        [sys.executable, "-m", "data.stress.generate_stress", "--out", str(out_dir)],
        cwd=REPO_ROOT,
        env=env,
        check=True,
        capture_output=True,
    )


def test_fresh_runs_are_byte_identical(tmp_path: Path) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    run_generator(first)
    run_generator(second)
    for name in (CSV_NAME, MANIFEST_NAME):
        assert (first / name).read_bytes() == (second / name).read_bytes()


def test_hash_seed_does_not_change_output(tmp_path: Path) -> None:
    seed_one = tmp_path / "seed_one"
    seed_two = tmp_path / "seed_two"
    run_generator(seed_one, hash_seed="1")
    run_generator(seed_two, hash_seed="2")
    for name in (CSV_NAME, MANIFEST_NAME):
        assert (seed_one / name).read_bytes() == (seed_two / name).read_bytes()


def test_committed_files_equal_a_fresh_run(tmp_path: Path) -> None:
    run_generator(tmp_path)
    for name in (CSV_NAME, MANIFEST_NAME):
        assert (tmp_path / name).read_bytes() == (STRESS_DIR / name).read_bytes()


def test_row_counts_ids_and_label() -> None:
    rows = read_rows()
    assert len(rows) == 300
    assert [row["query_id"] for row in rows] == [f"S-{index:04d}" for index in range(1, 301)]
    for n in (1, 2, 3):
        assert sum(1 for row in rows if int(row["n_amenities"]) == n) == 100
    assert all(row["label"] == LABEL for row in rows)


def test_expected_sets_match_a_plain_scan_of_the_listings() -> None:
    listings = read_listings()
    for row in read_rows():
        amenities = row["amenities"].split(";")
        community = row["community"]
        assert len(amenities) == int(row["n_amenities"])
        assert amenities == sorted(amenities)
        assert set(amenities) <= set(CANONICAL)
        recomputed = sorted(
            listing["listing_id"]
            for listing in listings
            if set(amenities) <= set(listing["amenities"])
            and (community == "" or listing["community"] == community)
        )
        stored = row["expected_listing_ids"].split(";")
        assert stored == recomputed
        assert 1 <= len(stored) <= 10


def test_no_amenity_and_community_pair_repeats() -> None:
    pairs = [(row["amenities"], row["community"]) for row in read_rows()]
    assert len(set(pairs)) == 300


def test_alias_lists_share_no_phrase() -> None:
    query_phrases = [phrase for name in CANONICAL for phrase in ALIASES[name]]
    description_phrases = [phrase for name in CANONICAL for phrase in DESCRIPTION_ALIASES[name]]
    shared = {phrase.casefold() for phrase in query_phrases} & {
        phrase.casefold() for phrase in description_phrases + CANONICAL
    }
    assert shared == set()
    assert len({phrase.casefold() for phrase in query_phrases}) == 80


def test_alias_keys_follow_the_vocabulary_with_two_phrasings_each() -> None:
    assert list(ALIASES) == CANONICAL
    assert all(len(ALIASES[name]) == 2 for name in CANONICAL)


def test_no_query_alias_contains_a_canonical_name() -> None:
    for name in CANONICAL:
        for phrase in ALIASES[name]:
            for canonical in CANONICAL:
                assert not has_phrase(canonical, phrase), (phrase, canonical)


def test_no_frame_contains_a_canonical_name_or_an_alias() -> None:
    phrases = (
        CANONICAL
        + [phrase for name in CANONICAL for phrase in DESCRIPTION_ALIASES[name]]
        + [phrase for name in CANONICAL for phrase in ALIASES[name]]
    )
    assert len(TEMPLATES["frames"]) == 6
    for frame in TEMPLATES["frames"]:
        assert "{amenities}" in frame and "{community_part}" in frame
        fixed_text = frame.replace("{amenities}", "").replace("{community_part}", "")
        for phrase in phrases:
            assert not has_phrase(phrase, fixed_text), (frame, phrase)


FORBIDDEN_FRAME_WORDS = [
    "apartment",
    "apartments",
    "flat",
    "flats",
    "villa",
    "villas",
    "townhouse",
    "townhouses",
    "studio",
    "studios",
    "rent",
    "rental",
    "lease",
    "buy",
    "purchase",
    "sale",
    "furnished",
    "unfurnished",
    "available",
    "vacant",
    "bed",
    "beds",
    "bedroom",
    "bedrooms",
    "aed",
]


def test_no_frame_names_a_type_field_price_or_community() -> None:
    for frame in TEMPLATES["frames"]:
        fixed_text = frame.replace("{amenities}", "").replace("{community_part}", "")
        for word in FORBIDDEN_FRAME_WORDS:
            assert not has_phrase(word, fixed_text), (frame, word)


def test_no_query_text_contains_a_canonical_name() -> None:
    for row in read_rows():
        for canonical in CANONICAL:
            assert not has_phrase(canonical, row["query"]), (row["query_id"], canonical)


def test_manifest_hashes_match_the_files() -> None:
    manifest = json.loads((STRESS_DIR / MANIFEST_NAME).read_text(encoding="utf-8"))
    sources = {
        "listings.jsonl": LISTINGS_PATH,
        "templates.json": STRESS_DIR / "templates.json",
        "query_aliases.json": STRESS_DIR / "query_aliases.json",
        CSV_NAME: STRESS_DIR / CSV_NAME,
    }
    assert set(manifest["sha256"]) == set(sources)
    for name, path in sources.items():
        assert manifest["sha256"][name] == hashlib.sha256(path.read_bytes()).hexdigest()


def test_committed_text_files_have_no_carriage_returns() -> None:
    for name in (CSV_NAME, "templates.json", "query_aliases.json"):
        assert b"\r" not in (STRESS_DIR / name).read_bytes()
