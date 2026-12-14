"""LIMIT-small behaviour check: BM25 and exact vector search over the LIMIT paper's small set.

LIMIT (Weller et al., "On the Theoretical Limitations of Embedding-Based Retrieval",
arXiv:2508.21038) is a third-party benchmark. Its data comes from google-deepmind/limit under
CC-BY 4.0, is read from the ignored folder data/external/limit-small and is never copied into the
repository. It is a behaviour check, not a contest (research D10, D28). The recall scorer is the
owner's eval/recall.py::recall_at_k, loaded through eval.run.load_scorer; this module computes no
recall of its own.

Two phases, as in eval.run:

    python -m eval.limit --embed   embed documents and queries through TEI into the LIMIT cache
    python -m eval.limit           score from that cache only (no TEI, no database)

Exit codes: 0 on success, 1 on a failure, 2 when the run is blocked (missing data, scorer or
TEI_URL). A run writes its output folder only after every query has been scored.
"""

import argparse
import json
import math
import os
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from eval.metrics import appendix_f
from eval.run import RUNS_DIR, RunStopped, git_state, load_scorer, sha256_file, write_run
from eval.stats import beta_on_sum_ci
from eval.tei_gate import CARD_TASK
from src.embeddings import (
    FULL_DIM,
    MODEL_ID,
    MODEL_REVISION,
    SHORT_DIM,
    TEI_IMAGE,
    EmbeddingError,
    TeiClient,
    Vector,
    VectorCache,
    cosine,
    query_input,
    shorten,
)
from src.retrieval.bm25 import BM25, K1, B

REPO_ROOT = Path(__file__).resolve().parents[1]
LIMIT_DIR = REPO_ROOT / "data" / "external" / "limit-small"
LIMIT_DIR_LABEL = "data/external/limit-small"
CACHE_NAME = "vectors.jsonl"
DATA_FILES = ("corpus.jsonl", "queries.jsonl", "qrels.jsonl")
# The published counts of data/limit-small (221,179 bytes in three files). Tests pass their own.
PUBLISHED_COUNTS: Mapping[str, int] = {"documents": 46, "queries": 1000, "qrel_rows": 2000}
K_VALUES = (2, 10, 20)
TOP_N = max(K_VALUES)
RETRIEVERS = ("bm25", "vector-1024", "vector-256")
# Uncapped is the primary definition, capped the secondary one (owner's scorer, research D33).
DEFINITIONS = (("uncapped", False), ("capped", True))
ALPHA = 0.05
RUN_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}")
PAPER_SOURCE = (
    "reported by Weller et al., arXiv:2508.21038 v2, Appendix F, Table 2; not computed here"
)
PAPER_APPENDIX_F: Mapping[str, float] = {
    "graph_density": 0.085481,
    "average_query_strength": 28.4653,
}
LIMIT_NOTICE = (
    "LIMIT is a third-party benchmark (Weller et al., arXiv:2508.21038; data from "
    "google-deepmind/limit, CC-BY 4.0). This project did not invent it. The property listings "
    "in this repository are invented; this run does not use them."
)
ATTRIBUTION = (
    "The LIMIT data comes from `google-deepmind/limit` on GitHub: `data/limit-small`, 221,179 "
    "bytes in three files, licensed CC-BY 4.0, (c) 2025 Google LLC. It is stored in the ignored "
    "`data/external/` folder and is not committed. The README cites the generator code, "
    "`code/generate_limit_dataset.ipynb`."
)


LIMIT_CACHE_NOTICE = (
    "Vectors of LIMIT-small text (google-deepmind/limit, data/limit-small, CC-BY 4.0, (c) 2025 "
    "Google LLC), a third-party benchmark, not invented by this project. Keys are SHA-256 hashes "
    "of the exact UTF-8 text embedded."
)


def limit_cache(path: Path) -> VectorCache:
    """The LIMIT vector cache: its header says invented false, so listing vectors cannot mix in."""
    return VectorCache(path, notice=LIMIT_CACHE_NOTICE, invented=False)


@dataclass(frozen=True)
class LimitData:
    """The validated LIMIT-small set. Documents carry the text that is embedded."""

    documents: tuple[tuple[str, str], ...]
    queries: tuple[tuple[str, str], ...]
    qrels: Mapping[str, frozenset[str]]
    counts: Mapping[str, int]
    file_hashes: Mapping[str, str]
    file_bytes: Mapping[str, int]


def document_text(title: str, text: str) -> str:
    """Return the text embedded for a document: its title and text joined by a space.

    All 46 documents have an empty title, so for this data the embedded text is the text alone.
    The embedding text used by the paper's evaluation is not in the data folder and was not
    checked, so this rule is ours and is written into declarations.json.
    """
    return " ".join(part for part in (title, text) if part)


def missing_message(missing: Sequence[str]) -> str:
    names = ", ".join(missing)
    return (
        f"LIMIT-small data is missing: {names}. It comes from google-deepmind/limit, folder "
        "data/limit-small (221,179 bytes in three files, CC-BY 4.0, (c) 2025 Google LLC; the owner "
        "approved the download on 11 December 2026, research D28). Put corpus.jsonl, "
        f"queries.jsonl and qrels.jsonl in {LIMIT_DIR_LABEL}/."
    )


def _read_rows(path: Path) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            raise RunStopped(
                f"{path.name} line {number} is not valid JSON: {error.msg}", 1
            ) from None
        if not isinstance(row, dict):
            raise RunStopped(f"{path.name} line {number} is not a JSON object", 1)
        rows.append((number, row))
    return rows


def _string(row: Mapping[str, Any], key: str, where: str) -> str:
    value = row.get(key)
    if not isinstance(value, str):
        raise RunStopped(f"{where}: field {key!r} must be a string", 1)
    return value


def _check_count(label: str, found: int, expected: int) -> None:
    if found != expected:
        raise RunStopped(
            f"{label}: found {found}, expected {expected}; the data is not the published "
            "LIMIT-small set",
            1,
        )


def load_limit(
    data_dir: Path = LIMIT_DIR, expected_counts: Mapping[str, int] = PUBLISHED_COUNTS
) -> LimitData:
    """Read and validate the three LIMIT-small files. Any mismatch stops the run (exit 1)."""
    missing = [name for name in DATA_FILES if not (data_dir / name).is_file()]
    if missing:
        raise RunStopped(missing_message(missing), 2)
    corpus = _read_rows(data_dir / "corpus.jsonl")
    query_rows = _read_rows(data_dir / "queries.jsonl")
    qrel_rows = _read_rows(data_dir / "qrels.jsonl")
    _check_count("corpus.jsonl documents", len(corpus), expected_counts["documents"])
    _check_count("queries.jsonl queries", len(query_rows), expected_counts["queries"])
    _check_count("qrels.jsonl rows", len(qrel_rows), expected_counts["qrel_rows"])

    documents: list[tuple[str, str]] = []
    doc_ids: set[str] = set()
    for number, row in corpus:
        where = f"corpus.jsonl line {number}"
        doc_id = _string(row, "_id", where)
        if doc_id in doc_ids:
            raise RunStopped(f"{where}: duplicate document id {doc_id!r}", 1)
        doc_ids.add(doc_id)
        text = document_text(_string(row, "title", where), _string(row, "text", where))
        documents.append((doc_id, text))

    queries: list[tuple[str, str]] = []
    relevant: dict[str, set[str]] = {}
    for number, row in query_rows:
        where = f"queries.jsonl line {number}"
        query_id = _string(row, "_id", where)
        if query_id in relevant:
            raise RunStopped(f"{where}: duplicate query id {query_id!r}", 1)
        relevant[query_id] = set()
        queries.append((query_id, _string(row, "text", where)))

    seen_pairs: set[tuple[str, str]] = set()
    relevant_rows = 0
    for number, row in qrel_rows:
        where = f"qrels.jsonl line {number}"
        query_id = _string(row, "query-id", where)
        doc_id = _string(row, "corpus-id", where)
        score = row.get("score")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise RunStopped(f"{where}: score must be a number", 1)
        if not math.isfinite(score) or score < 0:
            raise RunStopped(f"{where}: score must be finite and not negative, got {score}", 1)
        if query_id not in relevant:
            raise RunStopped(f"{where}: unknown query {query_id!r}", 1)
        if doc_id not in doc_ids:
            raise RunStopped(f"{where}: unknown document {doc_id!r}", 1)
        if (query_id, doc_id) in seen_pairs:
            raise RunStopped(f"{where}: duplicate pair {query_id!r}, {doc_id!r}", 1)
        seen_pairs.add((query_id, doc_id))
        if score > 0:
            relevant[query_id].add(doc_id)
            relevant_rows += 1

    empty = [query_id for query_id, docs in relevant.items() if not docs]
    if empty:
        raise RunStopped(f"query {empty[0]!r} has no relevant document (score > 0)", 1)
    return LimitData(
        documents=tuple(documents),
        queries=tuple(queries),
        qrels={query_id: frozenset(docs) for query_id, docs in relevant.items()},
        counts={
            "documents": len(documents),
            "queries": len(queries),
            "qrel_rows": len(qrel_rows),
            "relevant_rows": relevant_rows,
        },
        file_hashes={name: sha256_file(data_dir / name) for name in DATA_FILES},
        file_bytes={name: (data_dir / name).stat().st_size for name in DATA_FILES},
    )


# ---------------------------------------------------------------- embedding


def embed_phase(data: LimitData, cache: VectorCache, client: Any) -> str:
    """Embed every document text (no instruction) and every query (the card's task), one per call.

    Vectors that are already cached are not sent again. A TEI failure stops the run and names the
    item; the cache is saved only when every item has succeeded.
    """
    jobs = [("document", doc_id, text) for doc_id, text in data.documents]
    jobs += [
        ("query", query_id, query_input(text, task=CARD_TASK)) for query_id, text in data.queries
    ]
    new = 0
    for kind, item_id, text in jobs:
        if text not in cache:
            new += 1
        try:
            cache.embed(text, client)
        except EmbeddingError as error:
            raise RunStopped(f"{kind} {item_id}: {error}", 1) from None
    if cache.dirty:
        cache.save()
    return f"embedded {new} new vectors; the LIMIT cache now holds {len(cache)} vectors"


def _tei_client(tei_url: str) -> TeiClient:
    """Connect to TEI and check it serves the pinned model, as eval.run does (research D21)."""
    client = TeiClient(tei_url)
    try:
        healthy = client.health()
        served = client.info() if healthy else {}
    except httpx.HTTPError:
        healthy, served = False, {}
    if not healthy:
        client.close()
        raise RunStopped(f"TEI at {tei_url} is not reachable or not healthy", 2)
    if served.get("model_id") != MODEL_ID or served.get("model_sha") != MODEL_REVISION:
        client.close()
        raise RunStopped(
            f"TEI serves {served.get('model_id')} at {served.get('model_sha')}, not the pinned "
            f"{MODEL_ID} at {MODEL_REVISION}; its vectors would be from another model",
            1,
        )
    return client


# ---------------------------------------------------------------- scoring


def rank_vectors(
    query: Sequence[float], documents: Mapping[str, Sequence[float]], dim: int, top_n: int = TOP_N
) -> list[str]:
    """Rank documents by cosine distance over the first ``dim`` values (the pgvector arithmetic).

    Distance is 1 minus the cosine, rounded to six decimal places. Ties go to the document ID,
    as in src/retrieval/vector.py.
    """
    query_short = shorten(query, dim)
    scored = [
        (round(1.0 - cosine(query_short, shorten(vector, dim)), 6), doc_id)
        for doc_id, vector in documents.items()
    ]
    scored.sort()
    return [doc_id for _, doc_id in scored[:top_n]]


def _cached_vector(cache: VectorCache, text: str, label: str) -> Vector:
    try:
        return cache.get(text)
    except EmbeddingError as error:
        raise RunStopped(f"{label}: {error}; run python -m eval.limit --embed first", 1) from None


def _checked_recall(value: object, query_id: str, name: str, k: int) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0.0 <= value <= 1.0
    ):
        raise ValueError(
            f"the scorer returned {value!r} for {query_id}, {name}, k={k}; not a recall in [0, 1]"
        )
    return float(value)


def score_queries(data: LimitData, cache: VectorCache, scorer: Any) -> list[dict[str, Any]]:
    """Rank every query with the three retrievers and score the top k with the owner's scorer.

    The scorer is called as eval.run calls it: scorer(top_k_list, expected_set, k, capped=...).
    """
    documents = {doc_id: _cached_vector(cache, text, doc_id) for doc_id, text in data.documents}
    bm25 = BM25(list(data.documents), k1=K1, b=B)
    per_query: list[dict[str, Any]] = []
    for query_id, text in data.queries:
        query_vector = _cached_vector(cache, query_input(text, task=CARD_TASK), f"query {query_id}")
        relevant = data.qrels[query_id]
        tops = {
            "bm25": [doc_id for doc_id, _ in bm25.search(text, TOP_N)],
            "vector-1024": rank_vectors(query_vector, documents, FULL_DIM),
            "vector-256": rank_vectors(query_vector, documents, SHORT_DIM),
        }
        retrievers: dict[str, Any] = {}
        for name in RETRIEVERS:
            top = tops[name]
            recall = {
                f"recall@{k}": {
                    label: _checked_recall(
                        scorer(list(top[:k]), relevant, k, capped=capped), query_id, name, k
                    )
                    for label, capped in DEFINITIONS
                }
                for k in K_VALUES
            }
            retrievers[name] = {"top": top, "recall": recall}
        per_query.append(
            {"query_id": query_id, "relevant": sorted(relevant), "retrievers": retrievers}
        )
    return per_query


def summarise(per_query: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Mean, n and the beta-on-sum interval per retriever, k and definition (eval.stats)."""
    summary: dict[str, Any] = {}
    for name in RETRIEVERS:
        summary[name] = {}
        for k in K_VALUES:
            key = f"recall@{k}"
            summary[name][key] = {}
            for label, _ in DEFINITIONS:
                scores = [item["retrievers"][name]["recall"][key][label] for item in per_query]
                low, high = beta_on_sum_ci(scores, alpha=ALPHA)
                summary[name][key][label] = {
                    "mean": math.fsum(scores) / len(scores),
                    "n": len(scores),
                    "ci_low": float(low),
                    "ci_high": float(high),
                }
    return summary


def appendix_check(qrels: Mapping[str, frozenset[str]]) -> dict[str, Any]:
    """Appendix F on the qrels, beside the paper's LIMIT row. A mismatch is reported, not hidden."""
    density, strength = appendix_f(qrels)
    matches = (
        round(density, 6) == PAPER_APPENDIX_F["graph_density"]
        and round(strength, 4) == PAPER_APPENDIX_F["average_query_strength"]
    )
    return {
        "computed": {"graph_density": density, "average_query_strength": strength},
        "reported": {"source": PAPER_SOURCE, **PAPER_APPENDIX_F},
        "matches_at_printed_precision": matches,
    }


# ---------------------------------------------------------------- outputs


def _json_text(payload: Mapping[str, Any]) -> str:
    return json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def declarations(data: LimitData, run_id: str, command: str) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "command": command,
        "notice": LIMIT_NOTICE,
        "data": {
            "source": "google-deepmind/limit, folder data/limit-small",
            "licence": "CC-BY 4.0",
            "copyright": "(c) 2025 Google LLC",
            "folder": LIMIT_DIR_LABEL,
            "files": {
                name: {"sha256": data.file_hashes[name], "bytes": data.file_bytes[name]}
                for name in DATA_FILES
            },
            "counts": dict(data.counts),
            "relevance": "a qrels row is relevant when score > 0",
            "document_text": (
                "title and text joined by a space; all documents have an empty title, so the "
                "text alone; no instruction"
            ),
        },
        "model": {"model_id": MODEL_ID, "revision": MODEL_REVISION, "image": TEI_IMAGE},
        "query_input": {"task": CARD_TASK, "format": "Instruct: {task}\\nQuery:{query}"},
        "retrievers": {
            "bm25": {
                "class": "src.retrieval.bm25.BM25",
                "tokenizer": "src.retrieval.bm25.tokenize",
                "k1": K1,
                "b": B,
                "note": "returns only documents with a positive score, as BM25.search does",
            },
            "vector-1024": {"dimensions": FULL_DIM, "metric": "1 - cosine, rounded to 6 places"},
            "vector-256": {
                "dimensions": SHORT_DIM,
                "metric": "1 - cosine over the first 256 values, rounded to 6 places",
            },
        },
        "ties": "by document ID",
        "filters": "none; LIMIT has no schema, so parsed filters do not apply",
        "k_values": list(K_VALUES),
        "top_n": TOP_N,
        "primary_definition": "uncapped",
        "secondary_definition": "capped",
        "recall_scorer": "eval/recall.py::recall_at_k, loaded by eval.run.load_scorer",
        "interval": {"method": "beta-on-sum (eval.stats.beta_on_sum_ci)", "alpha": ALPHA},
        "git": git_state(),
        "python": sys.version.split()[0],
    }


def _cell(stats: Mapping[str, Any]) -> str:
    return (
        f"{stats['mean']:.4f} (95% CI {stats['ci_low']:.4f} to {stats['ci_high']:.4f}; "
        f"n = {stats['n']})"
    )


def _table(summary: Mapping[str, Any], key: str, title: str) -> list[str]:
    names = {
        "bm25": f"BM25 (Python, k1 = {K1}, b = {B})",
        "vector-1024": "Vector, 1,024 dimensions",
        "vector-256": "Vector, 256 dimensions",
    }
    lines = [
        f"## Recall, {title}",
        "",
        "| Retriever | recall@2 | recall@10 | recall@20 |",
        "| --- | --- | --- | --- |",
    ]
    for name in RETRIEVERS:
        cells = [_cell(summary[name][f"recall@{k}"][key]) for k in K_VALUES]
        lines.append(f"| {names[name]} | " + " | ".join(cells) + " |")
    return lines


def render_summary(
    run_id: str, command: str, summary: Mapping[str, Any], appendix: Mapping[str, Any]
) -> str:
    computed = appendix["computed"]
    paper = appendix["reported"]
    lines = [
        f"# LIMIT-small behaviour check: run {run_id}",
        "",
        LIMIT_NOTICE,
        "",
        f"Command: `{command}`. Recall is scored by the owner's `eval/recall.py::recall_at_k`. "
        "Each query has its relevant documents from `qrels.jsonl` (score > 0); every query "
        "has at least one.",
        "",
        *_table(summary, "uncapped", "uncapped (primary)"),
        "",
        *_table(summary, "capped", "capped (secondary)"),
        "",
        "## Appendix F reproduction",
        "",
        "| Quantity | Computed in this run | Reported by Weller et al. (Table 2, LIMIT row) |",
        "| --- | --- | --- |",
        f"| Graph density | {computed['graph_density']:.6f} | {paper['graph_density']:.6f} |",
        f"| Average query strength | {computed['average_query_strength']:.4f} | "
        f"{paper['average_query_strength']:.4f} |",
        "",
        f"Matches the paper at printed precision: "
        f"{'yes' if appendix['matches_at_printed_precision'] else 'no'}. "
        "The paper's values are reported, not results of this run.",
        "",
        "## Reading these figures",
        "",
        "LIMIT's generator gives distractors only items that no query uses, so exact lexical "
        "matching finds the relevant set by construction (research D10). This table is a "
        "behaviour check, not a ranking, and it claims no win for any retriever.",
        "",
        "## Limits",
        "",
        "- LIMIT-small is one 46-document set from a third party, not a property-search set.",
        "- No filters are applied (LIMIT has no schema), so the parsed configuration is absent.",
        "- The vectors come from the pinned Qwen3-Embedding-0.6B at one TEI image on one machine.",
        "- BM25 returns only documents with a positive score, so a query that matches no token "
        "gets fewer than the top-k documents.",
        "",
        "## Attribution",
        "",
        ATTRIBUTION,
        "",
    ]
    return "\n".join(lines)


def score_and_write(
    data: LimitData,
    cache_path: Path,
    runs_dir: Path,
    scorer: Any,
    run_id: str,
    command: str,
) -> Path:
    """Score from the cache and write the run folder.

    Nothing is written until every query has been scored.
    """
    cache = limit_cache(cache_path)
    per_query = score_queries(data, cache, scorer)
    summary = summarise(per_query)
    appendix = appendix_check(data.qrels)
    results = {
        "counts": dict(data.counts),
        "k_values": list(K_VALUES),
        "top_n": TOP_N,
        "retrievers": summary,
        "appendix_f": appendix,
        "per_query": per_query,
    }
    files = {
        "declarations.json": _json_text(declarations(data, run_id, command)),
        "results.json": _json_text(results),
        "summary.md": render_summary(run_id, command, summary, appendix),
    }
    return write_run(runs_dir, run_id, files)


# ---------------------------------------------------------------- command line


def main(
    argv: Sequence[str] | None = None,
    *,
    data_dir: Path = LIMIT_DIR,
    cache_path: Path | None = None,
    runs_dir: Path = RUNS_DIR,
    scorer: Any = None,
    expected_counts: Mapping[str, int] = PUBLISHED_COUNTS,
) -> int:
    """Run one phase. Returns 0 on success, 1 on a failure and 2 when the run is blocked."""
    parser = argparse.ArgumentParser(
        description="Run the LIMIT-small behaviour check (research D10, D28)."
    )
    parser.add_argument(
        "--embed",
        action="store_true",
        help="embed documents and queries through TEI into the LIMIT cache",
    )
    parser.add_argument(
        "--run-id",
        help=(
            "folder name under eval/runs/ (default: limit-small- and the first 12 hex digits "
            "of the qrels SHA-256)"
        ),
    )
    args = parser.parse_args(argv)
    if args.embed and args.run_id:
        parser.error("--run-id applies only to scoring")
    if args.run_id is not None and not RUN_ID_PATTERN.fullmatch(args.run_id):
        parser.error("--run-id must be letters, digits, dots, underscores or hyphens")
    command = "python -m eval.limit " + " ".join(argv if argv is not None else sys.argv[1:])
    cache_file = cache_path if cache_path is not None else data_dir / CACHE_NAME
    try:
        data = load_limit(data_dir, expected_counts)
        if args.embed:
            tei_url = os.environ.get("TEI_URL")
            if not tei_url:
                raise RunStopped("TEI_URL is not set; see .env.example", 2)
            client = _tei_client(tei_url)
            try:
                print(embed_phase(data, limit_cache(cache_file), client))
            finally:
                client.close()
            return 0
        if scorer is None:
            scorer = load_scorer()
        run_id = args.run_id or f"limit-small-{data.file_hashes['qrels.jsonl'][:12]}"
        run_dir = score_and_write(data, cache_file, runs_dir, scorer, run_id, command)
        print(f"wrote {run_dir.name} to {runs_dir.name}/")
        return 0
    except RunStopped as stop:
        print(stop.message, file=sys.stderr)
        return stop.code
    except Exception as error:
        print(f"the LIMIT run failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
