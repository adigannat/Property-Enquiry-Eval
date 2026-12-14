"""Monday's TEI gate (research D21): five checks that must all pass before any vector row is run.

1. The TEI container log has no "MKL ERROR".
2. The model card's 2 x 2 query-document cosine matrix, with the card's exact strings and task, is
   within 0.005 of 0.7646, 0.1414, 0.1355 and 0.6000 (the card's vLLM row differs by up to 0.0026).
3. Repeated calls return identical vectors, for the card's four texts and ten listing texts.
4. Every vector returned is finite with unit norm.
5. For ten title queries, vector top-1 is the right listing at both 1,024 and 256 dimensions.

A title query is a listing's headline: the first sentence of its description and whether it is
for sale or rent. The ten listings are the first ten, by listing_id, whose building, bedrooms,
property type and sale-or-rent combination is unique, so each title has one right answer.

Run ``python -m eval.tei_gate`` with TEI_URL set and the ``tei`` Compose service up. It embeds
every listing and writes ``eval/gate/tei_gate.json``. Checks 1 to 4 say whether TEI serves the
model's own vectors; when they pass, the vectors are saved to the cache (``--no-save`` skips
this). Saving vectors scores nothing. Check 5 decides, with the others, whether the gate passed,
and the evaluation runner refuses vector rows unless it did. Exit status 1 means the gate failed.
"""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from src.documents import listing_text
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
    check_vector,
    cosine,
    query_input,
    shorten,
)
from src.listings import read_listings

REPORT_PATH = Path(__file__).resolve().parent / "gate" / "tei_gate.json"

# Copied exactly from the model card at the pinned revision (README.md, lines 128 to 141).
CARD_TASK = "Given a web search query, retrieve relevant passages that answer the query"
CARD_QUERIES = ("What is the capital of China?", "Explain gravity")
CARD_DOCUMENTS = (
    "The capital of China is Beijing.",
    "Gravity is a force that attracts two bodies towards each other. It gives weight to physical "
    "objects and is responsible for the movement of planets around the sun.",
)
CARD_MATRIX = ((0.7646, 0.1414), (0.1355, 0.6000))
CARD_TOLERANCE = 0.005
TITLE_COUNT = 10


def card_matrix(query_vectors: list[Vector], document_vectors: list[Vector]) -> list[list[float]]:
    """Cosine similarities, queries by rows and documents by columns."""
    return [[cosine(q, d) for d in document_vectors] for q in query_vectors]


def matrix_within(measured: list[list[float]], expected=CARD_MATRIX, tol=CARD_TOLERANCE) -> bool:
    return all(
        abs(m - e) <= tol
        for row_m, row_e in zip(measured, expected, strict=True)
        for m, e in zip(row_m, row_e, strict=True)
    )


def title_listings(rows: list[dict[str, Any]], count: int = TITLE_COUNT) -> list[dict[str, Any]]:
    """The first ``count`` listings by listing_id whose title has exactly one right answer."""

    def key(row: dict[str, Any]) -> tuple:
        return (row["building"], row["bedrooms"], row["property_type"], row["listing_type"])

    counts = Counter(key(row) for row in rows)
    unique = sorted((row for row in rows if counts[key(row)] == 1), key=lambda r: r["listing_id"])
    return unique[:count]


def title_query(row: dict[str, Any]) -> str:
    """The listing's headline: its description's first sentence, and sale or rent."""
    headline = row["description"].split(". ", 1)[0].rstrip(".")
    return f"{headline}, for {row['listing_type']}"


def top1(query_vector: Vector, listing_vectors: dict[str, Vector], dim: int) -> str:
    """The nearest listing by cosine distance rounded to six places, ties to listing_id (D5)."""
    query = shorten(query_vector, dim)
    scored = [
        (round(1.0 - cosine(query, shorten(vector, dim)), 6), listing_id)
        for listing_id, vector in listing_vectors.items()
    ]
    return min(scored)[1]


def mkl_errors() -> int:
    """Count lines containing "MKL ERROR" in the tei service's log."""
    log = subprocess.run(
        ["docker", "compose", "logs", "--no-color", "tei"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    ).stdout
    if "text_embeddings_router" not in log:
        raise RuntimeError("could not read the tei service log from docker compose")
    return sum("MKL ERROR" in line.upper() for line in log.splitlines())


def run_gate(client: TeiClient, cache: VectorCache) -> dict[str, Any]:
    info = client.info()
    served = {"model_id": info.get("model_id"), "model_sha": info.get("model_sha")}
    checks: dict[str, Any] = {}

    query_texts = [query_input(q, CARD_TASK) for q in CARD_QUERIES]
    first = [client.embed(text) for text in (*query_texts, *CARD_DOCUMENTS)]
    second = [client.embed(text) for text in (*query_texts, *CARD_DOCUMENTS)]
    measured = card_matrix(first[:2], first[2:])
    checks["2_card_matrix"] = {
        "measured": [[round(value, 6) for value in row] for row in measured],
        "expected": [list(row) for row in CARD_MATRIX],
        "tolerance": CARD_TOLERANCE,
        "passed": matrix_within(measured),
    }

    rows = read_listings()
    listing_vectors: dict[str, Vector] = {}
    for row in rows:
        text = listing_text(row)
        vector = client.embed(text)
        cache.put(text, vector)
        listing_vectors[row["listing_id"]] = vector
    repeat_rows = rows[:10]
    repeats_equal = first == second and all(
        client.embed(listing_text(row)) == listing_vectors[row["listing_id"]] for row in repeat_rows
    )
    checks["3_repeat_identical"] = {
        "texts": len(first) + len(repeat_rows),
        "passed": repeats_equal,
    }

    titles = title_listings(rows)
    title_results = []
    for row in titles:
        text = query_input(title_query(row))
        vector = client.embed(text)
        cache.put(text, vector)
        title_results.append(
            {
                "listing_id": row["listing_id"],
                "query": title_query(row),
                "top1_1024": top1(vector, listing_vectors, FULL_DIM),
                "top1_256": top1(vector, listing_vectors, SHORT_DIM),
            }
        )
    checks["5_title_top1"] = {
        "queries": title_results,
        "passed": all(
            r["top1_1024"] == r["listing_id"] and r["top1_256"] == r["listing_id"]
            for r in title_results
        ),
    }

    all_vectors = [*first, *second, *listing_vectors.values()]
    norm_ok = True
    for vector in all_vectors:
        try:
            check_vector(vector)
        except EmbeddingError:
            norm_ok = False
    checks["4_finite_unit_norm"] = {"vectors": len(all_vectors), "passed": norm_ok}

    errors = mkl_errors()
    checks["1_no_mkl_error"] = {"mkl_error_lines": errors, "passed": errors == 0}

    return {
        "notice": "TEI gate for the pinned embedding model; research D21.",
        "model_id": MODEL_ID,
        "revision": MODEL_REVISION,
        "image": TEI_IMAGE,
        "served": served,
        "checks": dict(sorted(checks.items())),
        "passed": all(check["passed"] for check in checks.values())
        and served["model_id"] == MODEL_ID
        and served["model_sha"] == MODEL_REVISION,
    }


SERVING_CHECKS = ("1_no_mkl_error", "2_card_matrix", "3_repeat_identical", "4_finite_unit_norm")


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description="Run the five-check TEI gate (research D21).")
    cli.add_argument("--report", type=Path, default=REPORT_PATH, help="where to write the report")
    cli.add_argument("--no-save", action="store_true", help="do not save vectors to the cache")
    args = cli.parse_args(argv)
    tei_url = os.environ.get("TEI_URL")
    if not tei_url:
        print("TEI_URL is not set; see .env.example", file=sys.stderr)
        return 2
    client = TeiClient(tei_url)
    try:
        if not client.health():
            print(f"TEI at {tei_url} is not healthy; start it with docker compose", file=sys.stderr)
            return 1
        cache = VectorCache()
        report = run_gate(client, cache)
    finally:
        client.close()
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    for name, check in report["checks"].items():
        print(f"{name}: {'pass' if check['passed'] else 'FAIL'}")
    print(f"served: {report['served']}")
    serving_ok = all(report["checks"][name]["passed"] for name in SERVING_CHECKS)
    if serving_ok and not args.no_save:
        cache.save()
        print(f"serving checks passed; {len(cache)} vectors saved to {cache.path}")
    if not report["passed"]:
        print("gate FAILED: the runner will not score vector rows", file=sys.stderr)
        return 1
    print("gate passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
