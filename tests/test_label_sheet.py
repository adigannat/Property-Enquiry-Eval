"""Checks for the labelling sheet. Every listing read here is invented."""

import csv
from pathlib import Path

from src.label_sheet import write_sheet
from src.listings import read_listings


def read_rows(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        return header, list(reader)


def test_sheet_holds_every_listing_once_in_seeded_order(tmp_path: Path) -> None:
    path = tmp_path / "sheet.csv"
    assert write_sheet(path, seed=7) == 320
    header, rows = read_rows(path)
    assert header[:2] == ["order", "listing_id"]
    assert len(rows) == 320
    assert [int(row[0]) for row in rows] == list(range(1, 321))
    ids = [row[1] for row in rows]
    assert sorted(ids) == sorted(row["listing_id"] for row in read_listings())
    assert len(set(ids)) == 320


def test_same_seed_gives_identical_files_and_different_seeds_differ(tmp_path: Path) -> None:
    first, second, other = tmp_path / "a.csv", tmp_path / "b.csv", tmp_path / "c.csv"
    write_sheet(first, seed=7)
    write_sheet(second, seed=7)
    write_sheet(other, seed=8)
    assert first.read_bytes() == second.read_bytes()
    assert [row[1] for row in read_rows(first)[1]] != [row[1] for row in read_rows(other)[1]]


def test_sheet_header_names_no_configuration_or_score(tmp_path: Path) -> None:
    path = tmp_path / "sheet.csv"
    write_sheet(path, seed=7)
    with path.open(encoding="utf-8", newline="") as handle:
        header = next(csv.reader(handle))
    for banned in ("bm25", "vector", "parsed", "score", "rank"):
        assert not any(banned in column.lower() for column in header), banned
