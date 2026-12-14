"""Validate the owner's hand-written question file (plan section 3; research D20, D30).

The owner writes data/questions/questions.csv by hand. read_questions reads it, checks every row
against plan section 3 and the listing data, and raises one QuestionFileError that names every
problem found. The evaluation runner imports read_questions. `python -m eval.questions [PATH]`
checks a file and prints its counts. Those figures describe the question file only; they are not
results.

Stale flags always come from src.listings.read_listings(), which also checks the listing file
against its manifest. The listing_ids argument only changes which IDs count as existing.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path

from eval.metrics import count_over_k, mean_ceiling
from src.listings import REPO_ROOT, read_listings

QUESTIONS_PATH: Path = REPO_ROOT / "data" / "questions" / "questions.csv"
COLUMNS: tuple[str, ...] = (
    "question_id",
    "question",
    "type",
    "expected_listing_ids",
    "labelled_by",
    "notes",
)
NO_MATCH = "NO_MATCH"

# Plan section 3, the type column of its template rows, with the 60-question mix. The mix table's
# first column calls the vague type "Vague wording"; the template rows' value is used here.
TYPE_TARGETS: dict[str, int] = {
    "direct look-up": 12,
    "filter": 14,
    "comparison": 8,
    "vague": 10,
    "no match": 8,
    "stale listing": 8,
}
TYPES: tuple[str, ...] = tuple(TYPE_TARGETS)
NO_MATCH_TYPE = "no match"
STALE_TYPE = "stale listing"
PHRASINGS: tuple[str, ...] = ("typo", "terse")  # research D30
ROUTE_EXAMPLE = "route: read listings"

# Tags sit at the start of notes or after a semicolon, so free text with colons is safe.
_TAG = re.compile(r"(?:^|;)\s*(route|phrasing)\s*:([^;]*)")


@dataclass(frozen=True)
class Question:
    """One validated row of the question file. expected is None for NO_MATCH."""

    question_id: str
    question: str
    type: str
    expected: frozenset[str] | None
    labelled_by: str
    notes: str

    @property
    def answerable(self) -> bool:
        """Return True when the row names expected listings."""
        return self.expected is not None

    @property
    def phrasing(self) -> str | None:
        """Return "typo" or "terse" from a phrasing tag in notes, else None."""
        values = _tag_values(self.notes, "phrasing")
        return values[0] if values else None


class QuestionFileError(ValueError):
    """Raised with every problem found in the question file; errors names each one."""

    def __init__(self, errors: Sequence[str]) -> None:
        self.errors: tuple[str, ...] = tuple(errors)
        super().__init__("\n".join(self.errors))


def _tag_values(notes: str, key: str) -> list[str]:
    """Return the stripped values of every `key:` tag in notes, in order."""
    return [match.group(2).strip() for match in _TAG.finditer(notes) if match.group(1) == key]


def _read_records(path: Path) -> list[tuple[int, list[str]]]:
    """Return (line number, fields) for each CSV record, read as UTF-8 with an optional BOM."""
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            records: list[tuple[int, list[str]]] = []
            try:
                for row in reader:
                    records.append((reader.line_num, row))
            except csv.Error as exc:
                raise QuestionFileError(
                    [f"{path} line {reader.line_num}: cannot be read as CSV ({exc})"]
                ) from exc
    except UnicodeDecodeError as exc:
        raise QuestionFileError(
            [f"{path}: not valid UTF-8 ({exc.reason} at byte {exc.start})"]
        ) from exc
    return records


def _listing_ids(raw: str, known_ids: Collection[str]) -> tuple[list[str], list[str]]:
    """Split a semicolon-separated expected value; return its distinct IDs and the problems."""
    if raw.upper() == NO_MATCH:
        return [], [f"write {NO_MATCH} in capitals, or list listing IDs"]
    problems: list[str] = []
    ids: list[str] = []
    for item in (part.strip() for part in raw.split(";")):
        if item == "":
            problems.append(f"expected_listing_ids {raw!r} has an empty item")
        elif item == NO_MATCH:
            problems.append(f"{NO_MATCH} cannot be combined with listing IDs")
        else:
            ids.append(item)
    for listing_id, count in Counter(ids).items():
        if count > 1:
            problems.append(f"listing {listing_id} is listed {count} times")
    distinct = list(dict.fromkeys(ids))
    for listing_id in distinct:
        if listing_id not in known_ids:
            problems.append(f"listing {listing_id} does not exist in the listing data")
    return distinct, problems


def read_questions(
    path: Path = QUESTIONS_PATH, listing_ids: Collection[str] | None = None
) -> list[Question]:
    """Read and validate the whole file; raise QuestionFileError listing EVERY problem.

    listing_ids defaults to the IDs from src.listings.read_listings(). A header that does not match
    COLUMNS stops the check, because the rows cannot be read against it. Blank lines are skipped.
    """
    if not path.is_file():
        raise QuestionFileError(
            [f"{path}: no question file here; the owner writes it (plan section 3)"]
        )
    listings = read_listings()
    stale_ids = {row["listing_id"] for row in listings if row["stale"]}
    known_ids = (
        set(listing_ids) if listing_ids is not None else {row["listing_id"] for row in listings}
    )
    records = _read_records(path)
    if not records:
        raise QuestionFileError([f"{path}: the file is empty; its first row must be {COLUMNS}"])
    header_line, header = records[0]
    if header != list(COLUMNS):
        expected = list(COLUMNS)
        raise QuestionFileError(
            [f"{path} line {header_line}: header is {header}, expected {expected} in that order"]
        )

    errors: list[str] = []
    questions: list[Question] = []
    first_line_of: dict[str, int] = {}
    for line, row in records[1:]:
        if row == []:
            continue
        if len(row) != len(COLUMNS):
            errors.append(f"line {line}: expected {len(COLUMNS)} fields, found {len(row)}")
            continue
        fields = dict(zip(COLUMNS, (value.strip() for value in row), strict=True))
        qid = fields["question_id"]
        where = f"{qid} (line {line})" if qid else f"line {line}"
        qtype = fields["type"]
        raw = fields["expected_listing_ids"]
        notes = fields["notes"]

        # Rule 3: identifiers and the text fields are present; IDs are unique.
        if qid == "":
            errors.append(f"{where}: question_id is empty")
        elif qid in first_line_of:
            errors.append(f"{where}: question_id repeats line {first_line_of[qid]}")
        else:
            first_line_of[qid] = line
        if fields["question"] == "":
            errors.append(f"{where}: question is empty")
        if fields["labelled_by"] == "":
            errors.append(f"{where}: labelled_by is empty")

        # Rule 4: the type is one of the plan's types.
        if qtype not in TYPES:
            errors.append(f"{where}: type {qtype!r} is not one of {', '.join(TYPES)}")

        # Rule 5: the expected value is NO_MATCH or a list of existing, distinct listing IDs.
        ids: list[str] = []
        if raw == "":
            errors.append(f"{where}: expected_listing_ids is empty; write {NO_MATCH} or IDs")
        elif raw != NO_MATCH:
            ids, problems = _listing_ids(raw, known_ids)
            errors.extend(f"{where}: {problem}" for problem in problems)
            # Rule 7: an answerable question cannot expect a sold or let listing.
            for listing_id in ids:
                if listing_id in stale_ids:
                    errors.append(
                        f"{where}: listing {listing_id} is stale (sold or let); "
                        "an answerable question cannot expect it"
                    )

        # Rule 6: stale-listing and no-match rows are NO_MATCH.
        if qtype in (STALE_TYPE, NO_MATCH_TYPE) and raw != NO_MATCH:
            errors.append(
                f"{where}: a {qtype!r} question must have expected_listing_ids {NO_MATCH}"
            )

        # Rule 8: notes hold one non-empty route tag, which records how the IDs were found.
        routes = _tag_values(notes, "route")
        if not routes:
            errors.append(f"{where}: notes need a route tag, for example '{ROUTE_EXAMPLE}'")
        elif len(routes) > 1:
            errors.append(f"{where}: notes hold {len(routes)} route tags; keep one")
        elif routes[0] == "":
            errors.append(
                f"{where}: the route tag in notes is empty, for example '{ROUTE_EXAMPLE}'"
            )

        # Rule 9: a phrasing tag, if present, is typo or terse.
        phrasings = _tag_values(notes, "phrasing")
        if len(phrasings) > 1:
            errors.append(f"{where}: notes hold {len(phrasings)} phrasing tags; keep one")
        elif phrasings and phrasings[0] not in PHRASINGS:
            errors.append(
                f"{where}: phrasing {phrasings[0]!r} is not one of {', '.join(PHRASINGS)}"
            )

        questions.append(
            Question(
                question_id=qid,
                question=fields["question"],
                type=qtype,
                expected=None if raw == NO_MATCH else frozenset(ids),
                labelled_by=fields["labelled_by"],
                notes=notes,
            )
        )

    if errors:
        raise QuestionFileError(errors)
    return questions


def _print_summary(questions: list[Question]) -> None:
    """Print the counts for a valid file. Phrasing rows are counted apart from the type counts."""
    primary = [q for q in questions if q.phrasing is None]
    phrased = [q for q in questions if q.phrasing is not None]
    answerable = [q for q in primary if q.answerable]
    print(f"questions: {len(questions)}")
    print(f"primary rows (no phrasing tag): {len(primary)}")
    print(f"  answerable: {len(answerable)}; NO_MATCH: {len(primary) - len(answerable)}")
    print("type counts, primary rows, against the plan's 60-question mix:")
    counts = Counter(q.type for q in primary)
    for qtype in TYPES:
        print(f"  {qtype}: {counts[qtype]} of {TYPE_TARGETS[qtype]}")
    typo = sum(1 for q in phrased if q.phrasing == "typo")
    terse = sum(1 for q in phrased if q.phrasing == "terse")
    print(f"phrasing rows (research D30, outside the type counts): {len(phrased)}")
    print(f"  typo: {typo}; terse: {terse}")
    expected_counts = [len(q.expected) for q in answerable if q.expected is not None]
    print("answerable primary rows, by k (research D19):")
    if not expected_counts:
        print("  no answerable primary rows, so no figures")
    for k in (1, 3, 5):
        if expected_counts:
            over = count_over_k(expected_counts, k)
            ceiling = mean_ceiling(expected_counts, k)
            print(
                f"  k={k}: {over} with more than {k} expected listings; "
                f"mean recall ceiling {ceiling:.3f}"
            )
    print("These figures describe the question file only; they are not results.")


def main(argv: list[str] | None = None) -> int:
    """Check the question file. Return 0 when valid, 1 for problems in it, 2 when it is missing."""
    parser = argparse.ArgumentParser(description="Validate the question file and print its counts.")
    parser.add_argument("path", nargs="?", type=Path, default=QUESTIONS_PATH)
    args = parser.parse_args(argv)
    path: Path = args.path
    if not path.is_file():
        print(f"error: no question file at {path}", file=sys.stderr)
        return 2
    try:
        questions = read_questions(path)
    except QuestionFileError as exc:
        for message in exc.errors:
            print(message, file=sys.stderr)
        return 1
    _print_summary(questions)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
