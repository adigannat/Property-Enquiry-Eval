"""Checks for the evaluation runner: the gate rule, the missing scorer, the decision file, the
no-partial-output rule, the embedding phases, the stress slice, the descriptive plural row, the
detectable-difference row and one database-backed run (plan section 4; eval-results skill;
research D9, D18, D19, D22, D33, D34, D38, D41).

Every question and stress row here is an invented fixture written to tmp_path. None is one of the
owner's test questions. The scorer is a stub that returns a constant: it never reads the retrieved
list or the expected set, so no test here computes recall, and the owner's eval/recall.py is never
imported by a test. Nothing is written inside the repository. The one database test skips without
DATABASE_URL; a skip is not a pass.
"""

import csv
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path

import httpx
import psycopg
import pytest

from eval.run import (
    STRESS_LABEL,
    VECTOR_CONFIGURATIONS,
    RunStopped,
    detectable_difference_figures,
    detectable_difference_points,
    embed_phase,
    embed_stress_phase,
    main,
    nct_two_sided_power,
    read_stress,
    resolve_gate,
    sha256_file,
)
from eval.stats import t_ppf
from src.db.load import load_listings, load_vectors
from src.embeddings import CACHE_PATH, FULL_DIM, MODEL_ID, MODEL_REVISION, VectorCache, query_input
from src.listings import read_listings
from src.retrieval.parser import parse
from src.search import CONFIGURATIONS, DESCRIPTIVE_CONFIGURATIONS, Retrieval

ROWS = read_listings()
CHECKS = (
    "1_no_mkl_error",
    "2_card_matrix",
    "3_repeat_identical",
    "4_finite_unit_norm",
    "5_title_top1",
)
SCORER_MISSING_MESSAGE = (
    "eval/recall.py::recall_at_k is the owner's hand-written scorer (research D33); "
    "it does not exist yet, so no run can be scored."
)
HEADER = "question_id,question,type,expected_listing_ids,labelled_by,notes"
# Invented fixture questions. L-0005 and L-0017 are available listings; L-0029 is let.
FIXTURE = (
    (
        "Q-FX-01",
        "Invented fixture: a three-bedroom townhouse in Maelford?",
        "filter",
        "L-0005",
        "fixture",
        "route: read listings",
    ),
    (
        "Q-FX-02",
        "Invented fixture: a one-bedroom in Tirnova Quarter?",
        "filter",
        "L-0017",
        "fixture",
        "route: read listings; phrasing: typo",
    ),
    (
        "Q-FX-03",
        "Invented fixture: a five-bedroom villa on the moon?",
        "no match",
        "NO_MATCH",
        "fixture",
        "route: read listings",
    ),
    (
        "Q-FX-04",
        "Invented fixture: a one-bedroom flat in Tirnova Quarter?",
        "filter",
        "L-0017",
        "fixture",
        "route: read listings",
    ),
)
# The same invented ranking for every question; it is a fixture, not a retrieval result.
RANKED = ("L-0005", "L-0017", "L-0029", "L-0001", "L-0099")
LISTING_IDS = sorted(row["listing_id"] for row in ROWS)
STRESS_NAME = "stress_slice.csv"
STRESS_MANIFEST_NAME = "stress-MANIFEST.json"
STRESS_HEADER = (
    "query_id",
    "query",
    "n_amenities",
    "amenities",
    "community",
    "expected_listing_ids",
    "label",
)
# Invented stress rows with real listing IDs. Expected-set sizes are 3, 1, 2 and 6, so one row has
# more matches than k = 5 (research D19). The label is the stress slice's own.
STRESS_FIXTURE = (
    (
        "S-FX-01",
        "Invented fixture: a flat with a sea view?",
        "1",
        "sea view",
        "",
        ";".join(LISTING_IDS[:3]),
        "generated from templates; invented",
    ),
    (
        "S-FX-02",
        "Invented fixture: a flat with a sea view and a pool?",
        "2",
        "sea view;pool",
        "",
        ";".join(LISTING_IDS[:1]),
        "generated from templates; invented",
    ),
    (
        "S-FX-03",
        "Invented fixture: a flat with a sea view, a pool and a gym?",
        "3",
        "sea view;pool;gym",
        "",
        ";".join(LISTING_IDS[:2]),
        "generated from templates; invented",
    ),
    (
        "S-FX-04",
        "Invented fixture: a flat with a balcony and a pool?",
        "2",
        "balcony;pool",
        "",
        ";".join(LISTING_IDS[:6]),
        "generated from templates; invented",
    ),
)


def constant_scorer(retrieved, expected, k, *, capped):
    """A stub, not a recall: it returns a constant and reads neither argument."""
    return 0.5


def no_database(listings, cache, configurations):
    raise AssertionError("the database must not be reached in this test")


class FakeSearcher:
    """A duck-typed stand-in for Searcher with invented rankings. It never touches a database."""

    def __init__(self, fail_on: str | None = None) -> None:
        self.fail_on = fail_on
        self.configurations: set[str] = set()

    def retrieve(self, configuration, question, k=5):
        self.configurations.add(configuration)
        if question == self.fail_on:
            raise RuntimeError("fixture failure on purpose")
        return Retrieval(configuration, RANKED[:k], parse(question), False)


def fake_factory(searcher):
    @contextmanager
    def factory(listings, cache, configurations):
        yield searcher

    return factory


def write_questions(tmp_path: Path, rows=FIXTURE) -> Path:
    lines = [HEADER] + [",".join(row) for row in rows]
    path = tmp_path / "fixture_questions.csv"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def gate_report(failing=(), served_model=MODEL_ID) -> dict:
    checks = {name: {"passed": name not in failing} for name in CHECKS}
    return {
        "checks": checks,
        "served": {"model_id": served_model, "model_sha": MODEL_REVISION},
        "passed": not failing and served_model == MODEL_ID,
    }


def write_gate(tmp_path: Path, failing=(), served_model=MODEL_ID) -> Path:
    path = tmp_path / "tei_gate.json"
    path.write_text(json.dumps(gate_report(failing, served_model)), encoding="utf-8")
    return path


def write_decision(tmp_path: Path, payload: dict) -> Path:
    path = tmp_path / "check5-decision.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def write_query_cache(tmp_path: Path, *, include_stress: bool = True) -> Path:
    """A cache holding a unit vector for every fixture query, so the vector rows may run."""
    cache = VectorCache(tmp_path / "vectors.jsonl")
    unit = [1.0] + [0.0] * (FULL_DIM - 1)
    for _, question, *_ in FIXTURE:
        cache.put(query_input(question), unit)
    if include_stress:
        for row in STRESS_FIXTURE:
            cache.put(query_input(row[1]), unit)
    cache.save()
    return cache.path


def write_stress(tmp_path: Path, rows=STRESS_FIXTURE) -> Path:
    """Write a stress slice and a manifest that lists its SHA-256, as the real manifest does."""
    path = tmp_path / STRESS_NAME
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(STRESS_HEADER)
        writer.writerows(rows)
    manifest = tmp_path / STRESS_MANIFEST_NAME
    manifest.write_text(json.dumps({"sha256": {STRESS_NAME: sha256_file(path)}}), encoding="utf-8")
    return path


def run_main(
    tmp_path: Path,
    argv: list[str],
    *,
    gate: Path,
    decision: Path | None = None,
    factory=no_database,
    scorer=constant_scorer,
    cache: Path | None = None,
    rows=FIXTURE,
    questions: Path | None = None,
    stress_rows=STRESS_FIXTURE,
) -> int:
    return main(
        argv,
        questions_path=questions if questions is not None else write_questions(tmp_path, rows),
        gate_path=gate,
        decision_path=decision if decision is not None else tmp_path / "absent-decision.json",
        runs_dir=tmp_path / "runs",
        cache_path=cache if cache is not None else tmp_path / "absent-vectors.jsonl",
        scorer=scorer,
        searcher_factory=factory,
        stress_path=write_stress(tmp_path, stress_rows),
        stress_manifest_path=tmp_path / STRESS_MANIFEST_NAME,
    )


# ---------------------------------------------------------------- the gate rule (pure)


def test_a_passed_gate_allows_all_four_configurations(tmp_path: Path) -> None:
    outcome = resolve_gate(write_gate(tmp_path), tmp_path / "absent.json")
    assert outcome.configurations == CONFIGURATIONS
    assert dict(outcome.not_run) == {}
    assert outcome.record["passed"] is True
    assert outcome.record["decision"] is None


def test_a_finding_allows_all_four_and_records_the_decision(tmp_path: Path) -> None:
    decision = write_decision(
        tmp_path, {"decision": "finding", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    outcome = resolve_gate(write_gate(tmp_path, failing=("5_title_top1",)), decision)
    assert outcome.configurations == CONFIGURATIONS
    assert outcome.record["failed_checks"] == ["5_title_top1"]
    assert outcome.record["decision"]["decision"] == "finding"


def test_not_run_allows_bm25_only_and_names_the_three_rows(tmp_path: Path) -> None:
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    outcome = resolve_gate(write_gate(tmp_path, failing=("5_title_top1",)), decision)
    assert outcome.configurations == ("bm25",)
    assert set(outcome.not_run) == set(VECTOR_CONFIGURATIONS)
    assert all("not_run" in reason for reason in outcome.not_run.values())


def test_a_failed_gate_with_no_decision_stops_naming_both_options(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
    )
    err = capsys.readouterr().err
    assert code == 2
    assert "check 5" in err
    assert '"finding"' in err and '"not_run"' in err


def test_a_finding_cannot_cover_a_failed_serving_check(tmp_path: Path) -> None:
    decision = write_decision(
        tmp_path, {"decision": "finding", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    with pytest.raises(RunStopped, match="a finding can cover only a failed check 5") as caught:
        resolve_gate(write_gate(tmp_path, failing=("2_card_matrix",)), decision)
    assert caught.value.code == 2


@pytest.mark.parametrize(
    "payload",
    [
        {"decided_by": "fixture owner", "date": "2026-12-14"},
        {"decision": "maybe", "decided_by": "fixture owner", "date": "2026-12-14"},
        {"decision": "not_run", "decided_by": "  ", "date": "2026-12-14"},
        {"decision": "not_run", "decided_by": "fixture owner", "date": "14/12/2026"},
    ],
)
def test_a_malformed_decision_stops(tmp_path: Path, payload: dict) -> None:
    with pytest.raises(RunStopped, match="not a valid decision") as caught:
        resolve_gate(
            write_gate(tmp_path, failing=("5_title_top1",)), write_decision(tmp_path, payload)
        )
    assert caught.value.code == 2


def test_extra_keys_in_a_decision_are_allowed(tmp_path: Path) -> None:
    decision = write_decision(
        tmp_path,
        {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14", "notes": "x"},
    )
    outcome = resolve_gate(write_gate(tmp_path, failing=("5_title_top1",)), decision)
    assert outcome.configurations == ("bm25",)


def test_a_missing_gate_report_stops(tmp_path: Path) -> None:
    with pytest.raises(RunStopped, match="is missing") as caught:
        resolve_gate(tmp_path / "absent.json", tmp_path / "absent-decision.json")
    assert caught.value.code == 2


def test_an_inconsistent_gate_report_stops(tmp_path: Path) -> None:
    report = gate_report()
    report["checks"]["5_title_top1"]["passed"] = False  # passed is still true
    path = tmp_path / "tei_gate.json"
    path.write_text(json.dumps(report), encoding="utf-8")
    with pytest.raises(RunStopped, match="inconsistent") as caught:
        resolve_gate(path, tmp_path / "absent-decision.json")
    assert caught.value.code == 2


# ---------------------------------------------------------------- the run (pure, fake searcher)


def test_a_passed_gate_runs_all_four_and_writes_the_declared_comparisons(tmp_path: Path) -> None:
    searcher = FakeSearcher()
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "pass-run"],
        gate=write_gate(tmp_path),
        factory=fake_factory(searcher),
        cache=write_query_cache(tmp_path),
    )
    assert code == 0
    run_dir = tmp_path / "runs" / "pass-run"
    assert sorted(p.name for p in run_dir.iterdir()) == [
        "declarations.json",
        "results.json",
        "summary.md",
    ]
    results = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert all(results["configurations"][name]["run"] for name in CONFIGURATIONS)
    declared = results["declared_comparisons"]
    assert [row["run"] for row in declared] == [True, True]
    # The stub is constant, so every paired difference is zero: the comparison is identical.
    assert all(row["identical"] for row in declared)
    assert searcher.configurations == {*CONFIGURATIONS, *DESCRIPTIVE_CONFIGURATIONS}
    assert results["descriptive_comparison"]["run"] is True
    assert len(results["per_item"]["parsed"]) == len(FIXTURE)
    # The typo row is a subgroup: it is absent from the headline and present in the subgroup.
    bm25 = results["configurations"]["bm25"]
    assert results["primary_count"] == 3 and results["phrased_count"] == 1
    assert bm25["recall"]["uncapped"]["5"]["n"] == 2
    assert bm25["recall_typo_terse_subgroup"]["n"] == 1


def test_a_finding_scores_all_four_and_records_the_finding(tmp_path: Path) -> None:
    decision = write_decision(
        tmp_path, {"decision": "finding", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    searcher = FakeSearcher()
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "top_k_available", "--run-id", "finding-run"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=fake_factory(searcher),
        cache=write_query_cache(tmp_path),
    )
    assert code == 0
    results = json.loads(
        (tmp_path / "runs" / "finding-run" / "results.json").read_text(encoding="utf-8")
    )
    assert results["gate"]["failed_checks"] == ["5_title_top1"]
    assert results["gate"]["decision"]["decision"] == "finding"
    assert all(results["configurations"][name]["run"] for name in CONFIGURATIONS)


def test_not_run_scores_bm25_only_and_records_the_rest(tmp_path: Path) -> None:
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    searcher = FakeSearcher()
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "not-run"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=fake_factory(searcher),
    )
    assert code == 0
    # The descriptive plural row needs no vectors, so it runs even when the gate allows only BM25.
    assert searcher.configurations == {"bm25", "bm25-plural"}
    results = json.loads(
        (tmp_path / "runs" / "not-run" / "results.json").read_text(encoding="utf-8")
    )
    assert results["configurations"]["bm25"]["run"] is True
    for name in VECTOR_CONFIGURATIONS:
        assert results["configurations"][name]["run"] is False
        assert "not_run" in results["configurations"][name]["reason"]
    assert all(row["run"] is False for row in results["declared_comparisons"])


def test_a_passed_gate_without_cached_query_vectors_stops_before_scoring(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified"],
        gate=write_gate(tmp_path),
        factory=no_database,
    )
    assert code == 2
    assert "--embed" in capsys.readouterr().err


def test_a_missing_scorer_exits_2_with_the_exact_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # None in sys.modules makes the lazy import fail, whether or not eval/recall.py exists.
    monkeypatch.setitem(sys.modules, "eval.recall", None)
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified"],
        gate=write_gate(tmp_path),
        scorer=None,
    )
    assert code == 2
    assert capsys.readouterr().err.strip() == SCORER_MISSING_MESSAGE


def test_a_question_that_raises_leaves_no_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=fake_factory(FakeSearcher(fail_on=FIXTURE[1][1])),
    )
    assert code == 1
    assert "Q-FX-02" in capsys.readouterr().err
    assert not (tmp_path / "runs").exists()


def test_a_scorer_result_that_is_not_a_recall_stops_the_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=fake_factory(FakeSearcher()),
        scorer=lambda retrieved, expected, k, *, capped: 1.5,
    )
    assert code == 1
    assert "not a recall in [0, 1]" in capsys.readouterr().err
    assert not (tmp_path / "runs").exists()


def test_an_invalid_question_file_stops_and_names_every_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rows = (
        ("Q-FX-09", "Invented fixture: a bad type?", "bogus", "L-0005", "fixture", "route: x"),
        (
            "Q-FX-10",
            "Invented fixture: a stale listing?",
            "filter",
            "L-0029",
            "fixture",
            "route: x",
        ),
    )
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified"],
        gate=write_gate(tmp_path),
        rows=rows,
    )
    err = capsys.readouterr().err
    assert code == 1
    assert "type 'bogus' is not one of" in err
    assert "stale (sold or let)" in err


def test_an_existing_run_folder_is_never_overwritten(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    (tmp_path / "runs" / "taken").mkdir(parents=True)
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "taken"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=fake_factory(FakeSearcher()),
    )
    assert code == 2
    assert "already exists" in capsys.readouterr().err


def test_a_run_id_must_be_a_plain_folder_name(tmp_path: Path) -> None:
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "../escape"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=fake_factory(FakeSearcher()),
    )
    assert code == 2
    assert not (tmp_path / "escape").exists()


# ---------------------------------------------------------------- the embedding phase (no database)


def tei_transport(model_id: str = MODEL_ID, model_sha: str = MODEL_REVISION) -> httpx.MockTransport:
    """A stand-in for TEI that returns one unit vector per text. It serves no real model."""
    unit = [1.0] + [0.0] * (FULL_DIM - 1)

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/health":
            return httpx.Response(200)
        if request.url.path == "/info":
            return httpx.Response(200, json={"model_id": model_id, "model_sha": model_sha})
        if request.url.path == "/embed":
            return httpx.Response(200, json=[unit])
        return httpx.Response(404)

    return httpx.MockTransport(handler)


def test_the_embedding_phase_caches_every_query_vector(tmp_path: Path) -> None:
    cache_path = tmp_path / "vectors.jsonl"
    embed_phase(
        questions_path=write_questions(tmp_path),
        cache_path=cache_path,
        tei_url="http://tei.invalid",
        transport=tei_transport(),
    )
    cache = VectorCache(cache_path)
    assert len(cache) == len(FIXTURE)
    assert query_input(FIXTURE[0][1]) in cache


def test_the_embedding_phase_refuses_a_different_model(tmp_path: Path) -> None:
    cache_path = tmp_path / "vectors.jsonl"
    with pytest.raises(RunStopped, match="not the pinned") as caught:
        embed_phase(
            questions_path=write_questions(tmp_path),
            cache_path=cache_path,
            tei_url="http://tei.invalid",
            transport=tei_transport(model_id="other/model"),
        )
    assert caught.value.code == 1
    assert not cache_path.exists()


# ---------------------------------------------------------------- one database-backed run


# Three invented fixture questions: two answerable primary rows and one NO_MATCH row.
DB_ROWS = (FIXTURE[0], FIXTURE[2], FIXTURE[3])


@pytest.fixture(scope="module")
def database_loaded() -> None:
    """Load the listings and their cached vectors, as tests/test_stack.py does, because other
    database tests reload the table without vectors. Never calls TEI."""
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        assert load_listings(conn, ROWS) == len(ROWS)
        assert load_vectors(conn, ROWS, VectorCache()) == len(ROWS)


@pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="DATABASE_URL is not set; database test skipped"
)
def test_a_database_run_writes_the_declared_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, database_loaded: None
) -> None:
    # The scoring phase must not call TEI, so TEI_URL is removed from the environment.
    monkeypatch.delenv("TEI_URL", raising=False)
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "db-run"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=None,
        cache=CACHE_PATH,
        rows=DB_ROWS,
    )
    assert code == 0
    run_dir = tmp_path / "runs" / "db-run"
    assert sorted(p.name for p in run_dir.iterdir()) == [
        "declarations.json",
        "results.json",
        "summary.md",
    ]
    results = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert [r["question_id"] for r in results["per_item"]["bm25"]] == [q[0] for q in DB_ROWS]
    assert results["answerable_count"] == 2
    assert results["configurations"]["bm25"]["recall"]["uncapped"]["5"]["n"] == 2
    assert results["configurations"]["bm25"]["recall_typo_terse_subgroup"]["n"] == 0
    assert results["configurations"]["bm25"]["no_match"]["counts"]["expected"] == 1
    assert results["configurations"]["vector-1024"]["run"] is False
    assert all(row["run"] is False for row in results["declared_comparisons"])
    assert results["gate"]["decision"]["decision"] == "not_run"
    assert "invented" in (run_dir / "summary.md").read_text(encoding="utf-8")


def load_results(tmp_path: Path, run_id: str) -> dict:
    return json.loads((tmp_path / "runs" / run_id / "results.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- the stress slice (no database)


def test_a_valid_stress_slice_is_read_with_its_hashes(tmp_path: Path) -> None:
    path = write_stress(tmp_path)
    rows, info = read_stress(path, tmp_path / STRESS_MANIFEST_NAME, set(LISTING_IDS))
    assert [row.query_id for row in rows] == [row[0] for row in STRESS_FIXTURE]
    assert [row.n_amenities for row in rows] == [1, 2, 3, 2]
    assert info["sha256"] == sha256_file(path)
    assert info["manifest_sha256"] == sha256_file(tmp_path / STRESS_MANIFEST_NAME)
    assert info["rows"] == len(STRESS_FIXTURE)
    assert info["label"] == STRESS_LABEL


@pytest.mark.parametrize(
    ("row", "message"),
    [
        (
            ("S-FX-09", "Invented fixture: a flat?", "1", "sea view", "", "", "x"),
            "expected set is empty",
        ),
        (
            ("S-FX-09", "Invented fixture: a flat?", "4", "a;b;c;d", "", LISTING_IDS[0], "x"),
            "n_amenities must be 1, 2 or 3",
        ),
        (
            ("S-FX-09", "Invented fixture: a flat?", "2", "sea view", "", LISTING_IDS[0], "x"),
            "1 amenities for n_amenities 2",
        ),
        (
            ("S-FX-09", "Invented fixture: a flat?", "1", "sea view", "", "L-9999", "x"),
            "unknown listing IDs L-9999",
        ),
        (
            ("S-FX-09", "", "1", "sea view", "", LISTING_IDS[0], "x"),
            "query is empty",
        ),
    ],
)
def test_a_stress_row_that_breaks_a_rule_stops_the_run_and_names_it(
    tmp_path: Path, row: tuple, message: str
) -> None:
    path = write_stress(tmp_path, rows=(row,))
    with pytest.raises(RunStopped, match=message) as caught:
        read_stress(path, tmp_path / STRESS_MANIFEST_NAME, set(LISTING_IDS))
    assert caught.value.code == 1


def test_a_repeated_stress_query_id_stops_the_run(tmp_path: Path) -> None:
    path = write_stress(tmp_path, rows=(STRESS_FIXTURE[0], STRESS_FIXTURE[0]))
    with pytest.raises(RunStopped, match="query_id repeats"):
        read_stress(path, tmp_path / STRESS_MANIFEST_NAME, set(LISTING_IDS))


def test_a_stress_file_that_differs_from_its_manifest_is_blocked(tmp_path: Path) -> None:
    path = write_stress(tmp_path)
    (tmp_path / STRESS_MANIFEST_NAME).write_text(
        json.dumps({"sha256": {STRESS_NAME: "0" * 64}}), encoding="utf-8"
    )
    with pytest.raises(RunStopped, match="does not match the SHA-256") as caught:
        read_stress(path, tmp_path / STRESS_MANIFEST_NAME, set(LISTING_IDS))
    assert caught.value.code == 2


def test_a_missing_stress_slice_is_blocked(tmp_path: Path) -> None:
    with pytest.raises(RunStopped, match="is missing") as caught:
        read_stress(tmp_path / "absent.csv", tmp_path / STRESS_MANIFEST_NAME, set(LISTING_IDS))
    assert caught.value.code == 2


def test_the_stress_embedding_phase_caches_every_stress_query_vector(tmp_path: Path) -> None:
    cache_path = tmp_path / "vectors.jsonl"
    message = embed_stress_phase(
        stress_path=write_stress(tmp_path),
        manifest_path=tmp_path / STRESS_MANIFEST_NAME,
        cache_path=cache_path,
        tei_url="http://tei.invalid",
        transport=tei_transport(),
    )
    cache = VectorCache(cache_path)
    assert len(cache) == len(STRESS_FIXTURE)
    assert query_input(STRESS_FIXTURE[0][1]) in cache
    assert "embedded 4 stress query vectors" in message


def test_the_stress_embedding_phase_refuses_a_different_model(tmp_path: Path) -> None:
    cache_path = tmp_path / "vectors.jsonl"
    with pytest.raises(RunStopped, match="not the pinned") as caught:
        embed_stress_phase(
            stress_path=write_stress(tmp_path),
            manifest_path=tmp_path / STRESS_MANIFEST_NAME,
            cache_path=cache_path,
            tei_url="http://tei.invalid",
            transport=tei_transport(model_id="other/model"),
        )
    assert caught.value.code == 1
    assert not cache_path.exists()


def test_the_stress_embedding_flag_needs_tei_url(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("TEI_URL", raising=False)
    code = main(
        ["--embed-stress"],
        stress_path=write_stress(tmp_path),
        stress_manifest_path=tmp_path / STRESS_MANIFEST_NAME,
        cache_path=tmp_path / "vectors.jsonl",
    )
    assert code == 2
    assert "TEI_URL is not set" in capsys.readouterr().err


def test_stress_vectors_missing_block_the_vector_rows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified"],
        gate=write_gate(tmp_path),
        factory=fake_factory(FakeSearcher()),
        cache=write_query_cache(tmp_path, include_stress=False),
    )
    assert code == 2
    assert "--embed-stress" in capsys.readouterr().err


def test_the_stress_slice_is_scored_by_conjunct_and_kept_out_of_the_headline(
    tmp_path: Path,
) -> None:
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "stress-run"],
        gate=write_gate(tmp_path),
        factory=fake_factory(FakeSearcher()),
        cache=write_query_cache(tmp_path),
    )
    assert code == 0
    results = load_results(tmp_path, "stress-run")
    stress = results["stress_slice"]
    assert stress["label"] == STRESS_LABEL
    bm25 = stress["configurations"]["bm25"]
    assert bm25["label"] == STRESS_LABEL
    assert bm25["by_conjunct"]["1"]["n"] == 1
    assert bm25["by_conjunct"]["2"]["n"] == 2
    assert bm25["by_conjunct"]["3"]["n"] == 1
    # S-FX-04 has six expected listings, so it is the one question above k = 5 in its cell.
    cell = bm25["by_conjunct"]["2"]["uncapped"]["5"]
    assert cell["count_over_k"] == 1
    assert cell["mean_ceiling"] == pytest.approx((1.0 + 5 / 6) / 2)
    assert stress["configurations"]["bm25-plural"]["run"] is True
    assert stress["parser"]["questions"] == len(STRESS_FIXTURE)
    assert "no_match_without_predicate_ids" not in stress["parser"]
    assert stress["appendix_f"]["queries"] == len(STRESS_FIXTURE)
    # Stress rows never enter the owner's declared comparisons (research D9): n is the owner's 2.
    assert results["declared_comparisons"][0]["n"] == 2
    declarations = json.loads(
        (tmp_path / "runs" / "stress-run" / "declarations.json").read_text(encoding="utf-8")
    )
    assert declarations["data"]["stress_slice_sha256"] == sha256_file(tmp_path / STRESS_NAME)
    assert declarations["data"]["stress_manifest_sha256"] == sha256_file(
        tmp_path / STRESS_MANIFEST_NAME
    )
    summary = (tmp_path / "runs" / "stress-run" / "summary.md").read_text(encoding="utf-8")
    assert "generated from templates" in summary
    assert "Computed from an assumed SD of 0.3, not measured" in summary


# ---------------------------------------------------------------- the descriptive plural row


def test_the_plural_row_runs_under_a_not_run_gate_and_stays_out_of_the_holm_family(
    tmp_path: Path,
) -> None:
    decision = write_decision(
        tmp_path, {"decision": "not_run", "decided_by": "fixture owner", "date": "2026-12-14"}
    )
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "plural-run"],
        gate=write_gate(tmp_path, failing=("5_title_top1",)),
        decision=decision,
        factory=fake_factory(FakeSearcher()),
    )
    assert code == 0
    results = load_results(tmp_path, "plural-run")
    plural = results["descriptive_configurations"]["bm25-plural"]
    assert plural["run"] is True
    assert plural["label"] == "descriptive; outside the Holm family (research D22)"
    comparison = results["descriptive_plural_comparison"]
    assert comparison["id"] == "bm25-plural-vs-bm25"
    assert comparison["direction"] == "bm25-plural minus bm25"
    # Identical constant scores: nothing lost or gained, both tied on all primary answerable rows.
    assert comparison["questions_tied"] == 2
    assert comparison["questions_lost"] == 0 and comparison["questions_gained"] == 0
    assert "bm25-plural" not in {row["id"] for row in results["declared_comparisons"]}
    declarations = json.loads(
        (tmp_path / "runs" / "plural-run" / "declarations.json").read_text(encoding="utf-8")
    )
    assert declarations["configurations"]["descriptive_run"] == ["bm25-plural"]


# ---------------------------------------------------------------- the detectable difference (D18)


@pytest.mark.parametrize(
    ("n", "alpha", "published"),
    [(44, 0.025, 14.4), (44, 0.05, 13.0), (60, 0.025, 12.2), (60, 0.05, 11.0)],
)
def test_the_detectable_difference_reproduces_the_plan_values(
    n: int, alpha: float, published: float
) -> None:
    assert round(detectable_difference_points(n, alpha), 1) == published


def test_the_detectable_difference_matches_the_scipy_reference_to_four_decimals() -> None:
    # Reference values from scipy 1.7.3's non-central t, computed on a scratch file (not committed):
    # 14.3665, 12.9625, 12.2018 and 11.0311 points.
    assert detectable_difference_points(44, 0.025) == pytest.approx(14.3665, abs=1e-3)
    assert detectable_difference_points(44, 0.05) == pytest.approx(12.9625, abs=1e-3)
    assert detectable_difference_points(60, 0.025) == pytest.approx(12.2018, abs=1e-3)
    assert detectable_difference_points(60, 0.05) == pytest.approx(11.0311, abs=1e-3)


def test_the_non_central_t_power_is_eighty_percent_at_the_published_ncp() -> None:
    assert nct_two_sided_power(43, 3.176543, t_ppf(0.9875, 43)) == pytest.approx(0.8, abs=1e-4)


def test_a_tiny_sample_is_reported_as_nothing_detectable_not_clipped() -> None:
    figures = detectable_difference_figures(2)
    assert figures["run"] is True
    assert figures["steps"][0]["points"] > 100.0
    assert figures["steps"][0]["nothing_detectable_on_unit_scale"] is True
    assert detectable_difference_figures(1)["run"] is False


def test_a_null_fragility_count_is_stored_as_json_null_and_printed_not_reached(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The owner's eval/stats.py may return None when no zeroing reaches alpha. The runner must
    # store that as null and print it as "not reached". The stub stands in for that return value.
    monkeypatch.setattr("eval.run.fragility_count", lambda *args, **kwargs: None)
    code = run_main(
        tmp_path,
        ["--cited-set-rule", "verified", "--run-id", "null-fragility"],
        gate=write_gate(tmp_path),
        factory=fake_factory(FakeSearcher()),
        cache=write_query_cache(tmp_path),
    )
    assert code == 0
    results = load_results(tmp_path, "null-fragility")
    assert [row["fragility_count"] for row in results["declared_comparisons"]] == [None, None]
    summary = (tmp_path / "runs" / "null-fragility" / "summary.md").read_text(encoding="utf-8")
    assert "fragility not reached" in summary
