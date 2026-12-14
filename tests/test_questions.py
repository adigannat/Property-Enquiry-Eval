"""Tests for eval.questions, the question-file validator and its CLI (plan section 3; research D20).

Every question in this file is an invented FIXTURE, written to tmp_path inside each test. They are
not the owner's test questions, and the test never reads data/questions/. Listing IDs come from
data/listings/listings.jsonl through src.listings: L-0001 and L-0002 are available, L-0029 is let
and L-0203 is sold.
"""

import codecs
import csv
import io
from pathlib import Path

import pytest

from eval.questions import COLUMNS, Question, QuestionFileError, main, read_questions


def _write(tmp_path: Path, rows: list[list[str]], *, bom: bool = False, header=COLUMNS) -> Path:
    """Write a fixture CSV to tmp_path with LF line endings, optionally with a UTF-8 BOM."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    data = buffer.getvalue().encode("utf-8")
    if bom:
        data = codecs.BOM_UTF8 + data
    path = tmp_path / "questions.csv"
    path.write_bytes(data)
    return path


def _valid_rows() -> list[list[str]]:
    """Return five FIXTURE rows that pass every rule."""
    return [
        [
            "Q-T-01",
            "FIXTURE direct look-up",
            "direct look-up",
            "L-0001",
            "fixture writer",
            "route: read listings",
        ],
        [
            "Q-T-02",
            "FIXTURE filter",
            "filter",
            "L-0001 ; L-0002",
            "fixture writer",
            "route: query checked by reading; phrasing: typo",
        ],
        [
            "Q-T-03",
            "FIXTURE no match",
            "no match",
            "NO_MATCH",
            "fixture writer",
            "route: read listings",
        ],
        [
            "Q-T-04",
            "FIXTURE stale",
            "stale listing",
            "NO_MATCH",
            "fixture writer",
            "route: read listings; EXAMPLE: L-0029 is let",
        ],
        [
            "Q-T-05",
            "FIXTURE vague",
            "vague",
            "L-0002",
            "fixture writer",
            "route: read listings; phrasing: terse",
        ],
    ]


def _errors(path: Path, listing_ids=None) -> list[str]:
    """Return the errors from read_questions, failing the test if the file passes."""
    with pytest.raises(QuestionFileError) as info:
        read_questions(path, listing_ids)
    return list(info.value.errors)


def _has(errors: list[str], fragment: str) -> None:
    """Assert that one error contains the fragment."""
    assert any(fragment in error for error in errors), f"{fragment!r} not in {errors}"


def _one_row(tmp_path: Path, **changes: str) -> Path:
    """Return a file with a single FIXTURE row, with the named columns replaced."""
    base = {
        "question_id": "Q-T-01",
        "question": "FIXTURE question",
        "type": "filter",
        "expected_listing_ids": "L-0001",
        "labelled_by": "fixture writer",
        "notes": "route: read listings",
    }
    base.update(changes)
    return _write(tmp_path, [[base[column] for column in COLUMNS]])


def test_valid_file_parses_to_question_objects(tmp_path: Path) -> None:
    questions = read_questions(_write(tmp_path, _valid_rows()), listing_ids=None)
    assert [q.question_id for q in questions] == ["Q-T-01", "Q-T-02", "Q-T-03", "Q-T-04", "Q-T-05"]
    direct = questions[0]
    assert direct == Question(
        question_id="Q-T-01",
        question="FIXTURE direct look-up",
        type="direct look-up",
        expected=frozenset({"L-0001"}),
        labelled_by="fixture writer",
        notes="route: read listings",
    )
    assert direct.answerable and direct.phrasing is None
    # Spaces around the semicolon-separated items are allowed.
    assert questions[1].expected == frozenset({"L-0001", "L-0002"})
    assert questions[1].phrasing == "typo"
    assert questions[4].phrasing == "terse"
    no_match = questions[2]
    assert no_match.expected is None and not no_match.answerable


def test_bom_prefixed_file_parses(tmp_path: Path) -> None:
    questions = read_questions(_write(tmp_path, _valid_rows(), bom=True))
    assert len(questions) == 5
    assert questions[0].question_id == "Q-T-01"


def test_header_only_file_gives_no_questions(tmp_path: Path) -> None:
    assert read_questions(_write(tmp_path, [])) == []


def test_missing_file_names_the_path_and_the_owner(tmp_path: Path) -> None:
    missing = tmp_path / "absent.csv"
    errors = _errors(missing)
    _has(errors, str(missing))
    _has(errors, "the owner writes it")


def test_non_utf8_file_is_reported(tmp_path: Path) -> None:
    path = tmp_path / "questions.csv"
    # Invented bytes: a Latin-1 e-acute in the question text, which is not valid UTF-8.
    path.write_bytes(
        ",".join(COLUMNS).encode("utf-8")
        + b"\n"
        + b"Q-T-01,Caf\xe9,filter,L-0001,fixture writer,route: read listings\n"
    )
    _has(_errors(path), "not valid UTF-8")


def test_header_must_match_columns_in_order(tmp_path: Path) -> None:
    swapped = ("question", "question_id", "type", "expected_listing_ids", "labelled_by", "notes")
    errors = _errors(_write(tmp_path, _valid_rows(), header=swapped))
    _has(errors, "header is")
    _has(errors, "in that order")
    extra = (*COLUMNS, "extra")
    _has(_errors(_write(tmp_path, _valid_rows(), header=extra)), "header is")


def test_rule3_identifiers_and_text_fields(tmp_path: Path) -> None:
    rows = _valid_rows()
    rows[1][0] = "Q-T-01"  # repeats row 1 (line 2), so this row is line 3
    rows[2][0] = ""  # empty question_id
    rows[2][1] = "   "  # blank question
    rows[3][4] = ""  # empty labelled_by
    errors = _errors(_write(tmp_path, rows))
    _has(errors, "question_id is empty")
    _has(errors, "question_id repeats line 2")
    _has(errors, "question is empty")
    _has(errors, "labelled_by is empty")


def test_rule4_type_must_be_a_plan_type(tmp_path: Path) -> None:
    errors = _errors(_one_row(tmp_path, type="Filter"))
    _has(errors, "type 'Filter' is not one of")
    _has(_errors(_one_row(tmp_path, type="vague wording")), "type 'vague wording' is not one of")


def test_rule5_expected_listing_ids(tmp_path: Path) -> None:
    cases = {
        "": "expected_listing_ids is empty",
        "NO_MATCH;L-0001": "cannot be combined with listing IDs",
        "L-0001;;L-0002": "has an empty item",
        "L-0001;L-0001": "listed 2 times",
        "L-9999": "listing L-9999 does not exist",
        "no_match": "in capitals",
    }
    for raw, fragment in cases.items():
        _has(_errors(_one_row(tmp_path, expected_listing_ids=raw)), fragment)


def test_rule5_listing_ids_argument_sets_what_exists(tmp_path: Path) -> None:
    path = _one_row(tmp_path, expected_listing_ids="L-0001")
    _has(_errors(path, listing_ids={"L-0002"}), "listing L-0001 does not exist")
    assert read_questions(path, listing_ids={"L-0001"})[0].expected == frozenset({"L-0001"})


def test_rule6_no_match_types_must_be_no_match(tmp_path: Path) -> None:
    _has(
        _errors(_one_row(tmp_path, type="no match", expected_listing_ids="L-0001")),
        "must have expected_listing_ids NO_MATCH",
    )
    _has(
        _errors(_one_row(tmp_path, type="stale listing", expected_listing_ids="L-0002")),
        "must have expected_listing_ids NO_MATCH",
    )


def test_rule6_other_types_may_be_no_match(tmp_path: Path) -> None:
    # The plan is silent on NO_MATCH for other types, so the validator allows it.
    questions = read_questions(_one_row(tmp_path, type="filter", expected_listing_ids="NO_MATCH"))
    assert questions[0].expected is None


def test_rule7_answerable_question_cannot_expect_a_stale_listing(tmp_path: Path) -> None:
    errors = _errors(_one_row(tmp_path, expected_listing_ids="L-0029"))
    _has(errors, "listing L-0029 is stale")
    errors = _errors(_one_row(tmp_path, expected_listing_ids="L-0001;L-0203"))
    _has(errors, "listing L-0203 is stale")


def test_rule8_notes_need_one_route_tag(tmp_path: Path) -> None:
    _has(_errors(_one_row(tmp_path, notes="")), "need a route tag")
    _has(_errors(_one_row(tmp_path, notes="read listings")), "need a route tag")
    _has(_errors(_one_row(tmp_path, notes="route: ")), "the route tag in notes is empty")
    _has(
        _errors(_one_row(tmp_path, notes="route: read listings; route: query checked by reading")),
        "notes hold 2 route tags",
    )


def test_rule9_phrasing_tag_must_be_typo_or_terse(tmp_path: Path) -> None:
    _has(
        _errors(_one_row(tmp_path, notes="route: read listings; phrasing: slang")),
        "phrasing 'slang' is not one of typo, terse",
    )
    _has(
        _errors(_one_row(tmp_path, notes="route: read listings; phrasing: typo; phrasing: terse")),
        "notes hold 2 phrasing tags",
    )


def test_every_problem_is_reported_together(tmp_path: Path) -> None:
    rows = _valid_rows()
    rows[0][4] = ""  # row 1: no labeller
    rows[1][2] = "Filter"  # row 2: unknown type
    rows[2][3] = "L-0029"  # row 3: no-match row with an ID
    rows[4][5] = "phrasing: typo"  # row 5: no route tag
    errors = _errors(_write(tmp_path, rows))
    assert len(errors) >= 4
    _has(errors, "Q-T-01 (line 2): labelled_by is empty")
    _has(errors, "Q-T-02 (line 3): type 'Filter' is not one of")
    _has(errors, "Q-T-03 (line 4): a 'no match' question must have expected_listing_ids NO_MATCH")
    _has(errors, "Q-T-05 (line 6): notes need a route tag")


def test_wrong_field_count_is_reported_with_its_line(tmp_path: Path) -> None:
    rows = _valid_rows()
    rows[0] = rows[0][:5]
    _has(_errors(_write(tmp_path, rows)), "line 2: expected 6 fields, found 5")


def test_cli_valid_file_exits_0_and_prints_counts(tmp_path: Path, capsys) -> None:
    assert main([str(_write(tmp_path, _valid_rows()))]) == 0
    out = capsys.readouterr().out
    assert "questions: 5" in out
    assert "primary rows (no phrasing tag): 3" in out
    assert "direct look-up: 1 of 12" in out
    assert "phrasing rows (research D30, outside the type counts): 2" in out
    assert "k=1: 0 with more than 1 expected listings; mean recall ceiling 1.000" in out
    assert "These figures describe the question file only; they are not results." in out


def test_cli_problems_exit_1_with_one_line_each(tmp_path: Path, capsys) -> None:
    rows = _valid_rows()
    rows[0][4] = ""
    rows[2][3] = "L-0029"
    assert main([str(_write(tmp_path, rows))]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    lines = captured.err.strip().splitlines()
    assert len(lines) >= 2
    assert any("Q-T-01 (line 2): labelled_by is empty" in line for line in lines)
    assert any("Q-T-03 (line 4)" in line for line in lines)


def test_cli_missing_file_exits_2(tmp_path: Path, capsys) -> None:
    assert main([str(tmp_path / "absent.csv")]) == 2
    err = capsys.readouterr().err.strip()
    assert err.count("\n") == 0
    assert "no question file at" in err
