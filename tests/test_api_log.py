"""Checks for the unmapped-phrase log written by the API (research D23).

The questions and phrases here are invented fixtures. Nothing connects to a database: only
``log_unmapped`` is called, and it writes to a temporary folder.
"""

import json
import re

import pytest

from src.api.app import UNMAPPED_LOG_DEFAULT, log_unmapped

TIME_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
KEYS = ["time", "question", "configuration", "unmapped", "notice"]


def test_two_calls_append_two_ordered_json_lines(tmp_path):
    path = tmp_path / "unmapped.jsonl"
    question = "Is there a 2-bed flat near Jumeirah with a Ängle view or مكتب?"

    log_unmapped(question, "parsed", ["Ängle view", "مكتب"], path)
    log_unmapped("Any studio in Sharjah?", "bm25", ["near the beach"], path)

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    first, second = (json.loads(line) for line in lines)
    for record in (first, second):
        assert list(record) == KEYS
        assert TIME_PATTERN.match(record["time"])
        assert record["notice"] == (
            "Questions to an invented-listing prototype; no real property is described."
        )
    assert first["question"] == question
    assert first["configuration"] == "parsed"
    assert first["unmapped"] == ["Ängle view", "مكتب"]
    assert second["question"] == "Any studio in Sharjah?"
    assert second["configuration"] == "bm25"
    assert second["unmapped"] == ["near the beach"]
    # Non-ASCII text is written as is, not escaped.
    assert "Ängle" in lines[0]
    assert "مكتب" in lines[0]


def test_parent_folder_is_created_when_missing(tmp_path):
    path = tmp_path / "nested" / "logs" / "unmapped.jsonl"

    log_unmapped("Studio in Dubai?", "parsed", ["odd phrase"], path)

    assert path.is_file()
    assert json.loads(path.read_text(encoding="utf-8"))["unmapped"] == ["odd phrase"]


def test_path_that_is_a_directory_raises_oserror(tmp_path):
    directory = tmp_path / "unmapped.jsonl"
    directory.mkdir()

    with pytest.raises(OSError):
        log_unmapped("Studio in Dubai?", "parsed", ["odd phrase"], directory)


def test_default_path_is_under_logs_folder():
    assert UNMAPPED_LOG_DEFAULT.parts[-2:] == ("logs", "unmapped.jsonl")
