"""Checks for the LIMIT-small behaviour check (research D10, D28; plan section 4).

Every file here is a tiny invented fixture written to tmp_path, so no test reads
data/external/, needs TEI or a database, or imports the owner's eval/recall.py. The scorer is a
stub that records its arguments and returns a constant 0.5. It never computes recall, so these
tests check the wiring (which lists, which k, which definition reach the scorer), not the recall
values.
"""

import json
import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest

from eval.limit import (
    DATA_FILES,
    document_text,
    embed_phase,
    limit_cache,
    load_limit,
    main,
    rank_vectors,
    score_queries,
    summarise,
)
from eval.run import RunStopped
from eval.tei_gate import CARD_TASK
from src.embeddings import FULL_DIM, SHORT_DIM, VectorCache, query_input

FIXTURE_COUNTS = {"documents": 4, "queries": 3, "qrel_rows": 5}
DOCS = [
    ("A", "quokka quokka notes"),
    ("B", "tapir habitat"),
    ("C", "otter river"),
    ("D", "lemur tree"),
]
QUERIES = [("q0", "quokka"), ("q1", "otter"), ("q2", "lemur")]
# The last row is score 0, so it is not relevant and the pair q1, D is not a relevant pair.
QRELS = [("q0", "A", 1), ("q0", "B", 1), ("q1", "C", 1), ("q2", "D", 1), ("q1", "D", 0)]


def unit(components: Mapping[int, float]) -> list[float]:
    """A 1,024-value unit vector with the given components."""
    values = [0.0] * FULL_DIM
    for index, value in components.items():
        values[index] = value
    norm = math.sqrt(sum(value * value for value in values))
    return [value / norm for value in values]


def planar(angle: float) -> list[float]:
    """A unit vector in the plane of the first two values, at ``angle`` radians from the first."""
    return unit({0: math.cos(angle), 1: math.sin(angle)})


# Angles chosen so that document A is 0.0005 radians from D, and so that its distance rounds to
# 0.0 at six places. Exact arithmetic would put D first, so the test shows the rounding and the
# tie-break by ID.
VECTORS_DOC = {
    "A": planar(0.0005),
    "B": planar(math.radians(30)),
    "C": planar(math.radians(60)),
    "D": planar(0.0),
}
VECTORS_Q = {
    "q0": planar(0.0),
    "q1": planar(math.radians(60)),
    "q2": planar(math.radians(30)),
}


class RecordingScorer:
    """Records its arguments and returns 0.5. It never computes recall (module docstring)."""

    def __init__(self) -> None:
        self.calls: list[tuple[tuple[str, ...], frozenset[str], int, bool]] = []

    def __call__(self, ranked: Sequence[str], expected: Sequence[str], k: int, *, capped: bool):
        self.calls.append((tuple(ranked), frozenset(expected), k, capped))
        return 0.5


class FakeClient:
    """A TEI stand-in that answers one text per call from a fixed table of vectors."""

    def __init__(self, table: Mapping[str, list[float]]) -> None:
        self.table = table
        self.calls: list[str] = []

    def embed(self, text: str) -> list[float]:
        self.calls.append(text)
        return self.table[text]


def write_dataset(root: Path, docs=DOCS, queries=QUERIES, qrels=QRELS) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    corpus = "".join(json.dumps({"_id": i, "title": "", "text": t}) + "\n" for i, t in docs)
    query_lines = "".join(json.dumps({"_id": i, "text": t}) + "\n" for i, t in queries)
    qrel_lines = "".join(
        json.dumps({"query-id": q, "corpus-id": d, "score": s}) + "\n" for q, d, s in qrels
    )
    (root / "corpus.jsonl").write_text(corpus, encoding="utf-8")
    (root / "queries.jsonl").write_text(query_lines, encoding="utf-8")
    (root / "qrels.jsonl").write_text(qrel_lines, encoding="utf-8")
    return root


def fixture_cache(path: Path, skip_query: str | None = None) -> VectorCache:
    cache = limit_cache(path)
    for doc_id, text in DOCS:
        cache.put(document_text("", text), VECTORS_DOC[doc_id])
    for query_id, text in QUERIES:
        if query_id != skip_query:
            cache.put(query_input(text, task=CARD_TASK), VECTORS_Q[query_id])
    return cache


def test_missing_files_stop_with_exit_2_and_name_the_source(tmp_path, capsys):
    code = main(
        [],
        data_dir=tmp_path / "absent",
        cache_path=tmp_path / "vectors.jsonl",
        runs_dir=tmp_path / "runs",
        scorer=RecordingScorer(),
        expected_counts=FIXTURE_COUNTS,
    )
    err = capsys.readouterr().err
    assert code == 2
    for needle in ("google-deepmind/limit", "data/limit-small", "221,179", *DATA_FILES):
        assert needle in err
    assert not (tmp_path / "runs").exists()


@pytest.mark.parametrize(
    ("row_index", "field", "bad_value", "named"),
    [(3, "corpus-id", "ZZZ", "ZZZ"), (3, "query-id", "q9", "q9")],
)
def test_qrel_naming_an_unknown_id_stops_the_load(tmp_path, row_index, field, bad_value, named):
    qrels = list(QRELS)
    query_id, doc_id, score = qrels[row_index]
    if field == "corpus-id":
        doc_id = bad_value
    else:
        query_id = bad_value
    qrels[row_index] = (query_id, doc_id, score)
    root = write_dataset(tmp_path / "data", qrels=qrels)
    with pytest.raises(RunStopped) as caught:
        load_limit(root, FIXTURE_COUNTS)
    assert caught.value.code == 1
    assert named in caught.value.message


def test_count_mismatch_with_the_published_set_stops_the_load(tmp_path):
    root = write_dataset(tmp_path / "data")
    with pytest.raises(RunStopped) as caught:
        load_limit(root)  # the published counts: 46 documents, 1,000 queries
    assert caught.value.code == 1
    assert "expected 46" in caught.value.message


def test_load_reads_the_fixture_and_counts_only_positive_scores(tmp_path):
    data = load_limit(write_dataset(tmp_path / "data"), FIXTURE_COUNTS)
    assert data.counts == {"documents": 4, "queries": 3, "qrel_rows": 5, "relevant_rows": 4}
    assert data.qrels["q1"] == frozenset({"C"})
    assert set(data.file_hashes) == set(DATA_FILES)


def test_document_text_joins_title_and_text_with_a_space():
    assert document_text("Joined", "body") == "Joined body"
    assert document_text("", "body") == "body"


def test_embed_phase_sends_one_text_per_call_and_the_instruction_on_queries_only(tmp_path):
    data = load_limit(write_dataset(tmp_path / "data"), FIXTURE_COUNTS)
    table = {document_text("", t): VECTORS_DOC[i] for i, t in DOCS}
    table.update({query_input(t, task=CARD_TASK): VECTORS_Q[i] for i, t in QUERIES})
    client = FakeClient(table)
    cache_file = tmp_path / "vectors.jsonl"

    embed_phase(data, limit_cache(cache_file), client)

    expected_calls = [document_text("", t) for _, t in DOCS]
    expected_calls += [query_input(t, task=CARD_TASK) for _, t in QUERIES]
    assert client.calls == expected_calls
    assert not any(text.startswith("Instruct:") for text in client.calls[: len(DOCS)])
    assert all(
        text.startswith(f"Instruct: {CARD_TASK}\nQuery:") for text in client.calls[len(DOCS) :]
    )
    assert cache_file.exists()
    header = json.loads(cache_file.read_text(encoding="utf-8").splitlines()[0])
    assert header["invented"] is False  # third-party text, not invented by this project
    assert header["notice"].startswith("Vectors of LIMIT-small text")

    second = FakeClient(table)
    embed_phase(data, limit_cache(cache_file), second)
    assert second.calls == []  # every vector is already cached, so none is requested again


def test_rankings_at_1024_and_256_dimensions_can_differ(tmp_path):
    # P has its mass in the first two values; Z has half its mass beyond the first 256 values.
    # At 1,024 dimensions both are at cosine 1/sqrt(2) from the query, so ties go to the ID (A
    # before Z). At 256 dimensions Z's shortened vector points along the query, so Z ranks first.
    query = unit({0: 1.0})
    documents = {
        "A": unit({0: 1.0, 1: 1.0}),
        "Z": unit({0: 1.0, 300: 1.0}),
    }
    assert rank_vectors(query, documents, FULL_DIM) == ["A", "Z"]
    assert rank_vectors(query, documents, SHORT_DIM) == ["Z", "A"]


def test_scoring_ranks_by_rounded_distance_then_id_and_passes_top_k_to_the_scorer(tmp_path):
    data = load_limit(write_dataset(tmp_path / "data"), FIXTURE_COUNTS)
    scorer = RecordingScorer()
    per_query = score_queries(data, fixture_cache(tmp_path / "vectors.jsonl"), scorer)

    assert [item["query_id"] for item in per_query] == ["q0", "q1", "q2"]
    q0, q1, q2 = per_query
    assert q0["relevant"] == ["A", "B"]
    # A and D round to the same distance, so the ID decides. Unrounded, D would be first.
    assert q0["retrievers"]["vector-1024"]["top"] == ["A", "D", "B", "C"]
    assert q0["retrievers"]["vector-256"]["top"] == ["A", "D", "B", "C"]
    assert q0["retrievers"]["bm25"]["top"] == ["A"]  # BM25 returns positive scores only
    assert q1["retrievers"]["vector-1024"]["top"] == ["C", "B", "A", "D"]
    assert q2["retrievers"]["vector-1024"]["top"][0] == "B"

    # 3 queries x 3 retrievers x 3 values of k x 2 definitions, each one a scorer call.
    assert len(scorer.calls) == 54
    assert (("A", "D"), frozenset({"A", "B"}), 2, False) in scorer.calls
    assert (("A", "D", "B", "C"), frozenset({"A", "B"}), 20, True) in scorer.calls

    summary = summarise(per_query)
    cell = summary["vector-1024"]["recall@10"]["uncapped"]
    assert cell["mean"] == 0.5 and cell["n"] == 3
    assert cell["ci_low"] <= 0.5 <= cell["ci_high"]


def test_missing_cached_vector_stops_the_run_and_writes_nothing(tmp_path, capsys):
    root = write_dataset(tmp_path / "data")
    cache_file = tmp_path / "data" / "vectors.jsonl"
    fixture_cache(cache_file, skip_query="q2").save()
    runs = tmp_path / "runs"

    code = main(
        [],
        data_dir=root,
        cache_path=cache_file,
        runs_dir=runs,
        scorer=RecordingScorer(),
        expected_counts=FIXTURE_COUNTS,
    )

    assert code == 1
    assert "query q2" in capsys.readouterr().err
    assert not runs.exists()


def test_score_phase_writes_three_files_and_reruns_byte_identically(tmp_path, capsys):
    root = write_dataset(tmp_path / "data")
    cache_file = root / "vectors.jsonl"
    fixture_cache(cache_file).save()
    runs = tmp_path / "runs"

    def run(*args: str) -> int:
        return main(
            list(args),
            data_dir=root,
            cache_path=cache_file,
            runs_dir=runs,
            scorer=RecordingScorer(),
            expected_counts=FIXTURE_COUNTS,
        )

    assert run("--run-id", "first") == 0
    assert run("--run-id", "second") == 0
    first = runs / "first"
    assert {path.name for path in first.iterdir()} == {
        "declarations.json",
        "results.json",
        "summary.md",
    }
    results = json.loads((first / "results.json").read_text(encoding="utf-8"))
    assert "run_id" not in results  # so that a rerun under another ID gives the same bytes
    assert results["appendix_f"]["matches_at_printed_precision"] is False  # fixture, not LIMIT
    assert (first / "results.json").read_bytes() == (runs / "second" / "results.json").read_bytes()

    declarations = json.loads((first / "declarations.json").read_text(encoding="utf-8"))
    assert declarations["data"]["files"]["qrels.jsonl"]["bytes"] > 0
    assert declarations["model"]["revision"]
    assert "CC-BY 4.0" in declarations["data"]["licence"]
    summary = (first / "summary.md").read_text(encoding="utf-8")
    assert "third-party benchmark" in summary
    assert "google-deepmind/limit" in summary

    assert run("--run-id", "first") == 2  # committed runs are never overwritten
    assert "already exists" in capsys.readouterr().err


def test_missing_scorer_stops_with_exit_2(tmp_path, capsys, monkeypatch):
    root = write_dataset(tmp_path / "data")
    cache_file = root / "vectors.jsonl"
    fixture_cache(cache_file).save()
    monkeypatch.setitem(sys.modules, "eval.recall", None)  # makes the owner's module unimportable

    code = main(
        [],
        data_dir=root,
        cache_path=cache_file,
        runs_dir=tmp_path / "runs",
        expected_counts=FIXTURE_COUNTS,
    )

    assert code == 2
    assert "recall_at_k" in capsys.readouterr().err
    assert not (tmp_path / "runs").exists()


def test_embed_without_tei_url_stops_with_exit_2(tmp_path, capsys, monkeypatch):
    root = write_dataset(tmp_path / "data")
    monkeypatch.delenv("TEI_URL", raising=False)

    code = main(
        ["--embed"], data_dir=root, runs_dir=tmp_path / "runs", expected_counts=FIXTURE_COUNTS
    )

    assert code == 2
    assert "TEI_URL" in capsys.readouterr().err
