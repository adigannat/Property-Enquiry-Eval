"""Evaluation runner for the owner's question set (plan section 4; eval-results skill).

Phases, because this machine runs one heavy container at a time:

- ``python -m eval.run --embed`` needs TEI_URL. It checks that TEI serves the pinned model, embeds
  every question's query vector (``query_input(question)``) and saves the vector cache.
- ``python -m eval.run --embed-stress`` needs TEI_URL. It embeds the query vector of every row of
  the generated stress slice into the same cache. It does not need the question file.
- ``python -m eval.run --cited-set-rule {verified,top_k_available}`` needs DATABASE_URL. It scores
  the configurations the TEI gate allows, reading vectors from the cache only. It never calls TEI.
  It also scores the descriptive plural-only BM25 row (research D22), which needs no vectors, and
  the stress slice, labelled "generated from templates" and kept out of every headline figure.

Exit codes: 0, a run was written; 1, a failure (the question file has errors, or a question raised);
2, the run was blocked before scoring (the scorer or the gate decision is missing, the cache lacks a
query vector, the database does not hold the listings, a setting is missing, or the run folder
already exists). Nothing is written to ``eval/runs/`` unless every figure was computed. The run
folder is staged in a temporary folder and renamed into place last, so a crash leaves no partial
output.

The recall@k scorer is the owner's hand-written ``eval/recall.py::recall_at_k``. This module imports
it lazily and never falls back to another definition. The outputs say the listings and questions
are invented.
"""

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from functools import cache
from importlib.metadata import version
from pathlib import Path
from typing import Any

import httpx
import psycopg

from eval.metrics import (
    answer_figures,
    appendix_f,
    count_over_k,
    is_supported,
    mean_ceiling,
    no_match_counts,
    rate_with_ci,
    supported_answers,
)
from eval.questions import QUESTIONS_PATH, Question, QuestionFileError, read_questions
from eval.stats import (
    beta_on_sum_ci,
    fragility_count,
    holm_adjust,
    paired_t_comparison,
    t_ppf,
)
from src.answer.template import CITED_SET_RULES, Answer, compose
from src.embeddings import (
    CACHE_PATH,
    FULL_DIM,
    MODEL_ID,
    MODEL_REVISION,
    SHORT_DIM,
    TEI_IMAGE,
    EmbeddingError,
    TeiClient,
    VectorCache,
    query_input,
)
from src.listings import LISTINGS_PATH, read_listings
from src.retrieval import vector
from src.retrieval.vector import MissingVectorsError
from src.search import CONFIGURATIONS, DEFAULT_K, DESCRIPTIVE_CONFIGURATIONS, Searcher

REPO_ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = REPO_ROOT / "eval" / "runs"
GATE_REPORT_PATH = REPO_ROOT / "eval" / "gate" / "tei_gate.json"
DECISION_PATH = REPO_ROOT / "eval" / "gate" / "check5-decision.json"
SCORER_FILE = REPO_ROOT / "eval" / "recall.py"
SCORER_MISSING = (
    "eval/recall.py::recall_at_k is the owner's hand-written scorer (research D33); "
    "it does not exist yet, so no run can be scored."
)

NOTICE = (
    "Listings and questions are invented. Scored by eval/run.py from the committed question file, "
    "the invented listings and the committed vector cache."
)
K_VALUES = (1, 3, 5)
PRIMARY_K = 5
ALPHA = 0.05
VECTOR_CONFIGURATIONS = ("vector-1024", "vector-256", "parsed")
# Plan section 4 declares two comparisons for the Holm family, and one descriptive comparison.
DECLARED_PAIRS = (("bm25", "vector-1024"), ("parsed", "vector-1024"))
DESCRIPTIVE_PAIR = ("vector-1024", "vector-256")
# The plural-only row is compared with plain BM25, as "bm25-plural minus bm25" (research D22).
DESCRIPTIVE_PLURAL_PAIR = ("bm25-plural", "bm25")
# Research D18: paired t, 80% power, an assumed SD of 0.3 (never measured), two-sided alpha at each
# Holm step.
DETECTABLE_SD = 0.3
DETECTABLE_POWER = 0.8
DETECTABLE_STEPS = (("Holm step 1", 0.025), ("Holm step 2", 0.05))
STRESS_PATH = REPO_ROOT / "data" / "stress" / "stress_slice.csv"
STRESS_MANIFEST_PATH = REPO_ROOT / "data" / "stress" / "MANIFEST.json"
STRESS_LABEL = "generated from templates; invented"
STRESS_COLUMNS = (
    "query_id",
    "query",
    "n_amenities",
    "amenities",
    "community",
    "expected_listing_ids",
    "label",
)
STRESS_CONJUNCTS = (1, 2, 3)
STRESS_NOTICE = (
    "Generated from templates by data/stress/generate_stress.py. The rows are invented and kept "
    "apart from the owner's questions. They are a controlled wording test that favours parsed "
    "filters by construction (research D9, C4), so they enter no headline, comparison or answer "
    "figure."
)
DECISIONS = ("finding", "not_run")
DECISION_KEYS = ("decision", "decided_by", "date")
TITLE_CHECK = "5_title_top1"
RUN_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$")
PAPER_APPENDIX_F = {
    "source": (
        "reported by Weller et al., arXiv:2508.21038 v2, Appendix F, Table 2; not computed here"
    ),
    "LIMIT": {"graph_density": 0.085481, "average_query_strength": 28.4653},
    "NQ": {"graph_density": 0.0, "average_query_strength": 0.0},
    "FollowIR Core17": {"graph_density": 0.025641, "average_query_strength": 0.5912},
}


class RunStopped(Exception):
    """A run that stops with an exit code and a message. Code 1 is a failure, 2 a block."""

    def __init__(self, message: str, code: int) -> None:
        super().__init__(message)
        self.message = message
        self.code = code


def _blocked(message: str) -> RunStopped:
    return RunStopped(message, 2)


def _failed(message: str) -> RunStopped:
    return RunStopped(message, 1)


def _rel(path: Path) -> str:
    """A repository-relative path for outputs; a path outside the repository shows only its name."""
    try:
        return path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return path.name


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_json_object(path: Path, label: str) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise _blocked(
            f"{label} {_rel(path)} cannot be read as JSON ({type(error).__name__})"
        ) from None
    if not isinstance(raw, dict):
        raise _blocked(f"{label} {_rel(path)} must be a JSON object")
    return raw


# --- the TEI gate and the check-5 decision


@dataclass(frozen=True)
class GateOutcome:
    configurations: tuple[str, ...]
    not_run: Mapping[str, str]
    record: dict[str, Any]


def _is_iso_date(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def read_decision(path: Path) -> dict[str, Any]:
    """Read the owner's check-5 decision. Extra keys are allowed; the three keys are required."""
    raw = _read_json_object(path, "decision file")
    problems = [f"missing {key}" for key in DECISION_KEYS if key not in raw]
    if "decision" in raw and raw["decision"] not in DECISIONS:
        problems.append(f"decision must be one of {', '.join(DECISIONS)}")
    if "decided_by" in raw and (
        not isinstance(raw["decided_by"], str) or not raw["decided_by"].strip()
    ):
        problems.append("decided_by must be a non-empty string")
    if "date" in raw and not _is_iso_date(raw["date"]):
        problems.append("date must be an ISO date, YYYY-MM-DD")
    if problems:
        raise _blocked(f"{_rel(path)} is not a valid decision: {'; '.join(problems)}")
    return raw


def _decision_missing(failed: Sequence[str]) -> str:
    label = (
        "check 5 (5_title_top1)" if list(failed) == [TITLE_CHECK] else f"checks {', '.join(failed)}"
    )
    return (
        f"the TEI gate failed {label}. The owner must record a decision in "
        f"{_rel(DECISION_PATH)} before any run (research D41). "
        '{"decision": "finding", ...} scores all four configurations and discloses '
        "the failed check. "
        '{"decision": "not_run", ...} scores bm25 only, and records vector-1024, vector-256 and '
        "parsed as not run."
    )


def resolve_gate(gate_path: Path, decision_path: Path) -> GateOutcome:
    """Apply the TEI gate rule (research D21, D41) and say which configurations may run."""
    if not gate_path.exists():
        raise _blocked(
            f"{_rel(gate_path)} is missing; run python -m eval.tei_gate with TEI_URL set "
            "(research D21)"
        )
    report = _read_json_object(gate_path, "TEI gate report")
    checks = report.get("checks")
    passed = report.get("passed")
    served = report.get("served")
    if (
        not isinstance(checks, dict)
        or not checks
        or not all(
            isinstance(c, dict) and isinstance(c.get("passed"), bool) for c in checks.values()
        )
    ):
        raise _blocked("the TEI gate report has no valid checks")
    if not isinstance(passed, bool):
        raise _blocked("the TEI gate report's passed field is not a boolean")
    served_ok = (
        isinstance(served, dict)
        and served.get("model_id") == MODEL_ID
        and served.get("model_sha") == MODEL_REVISION
    )
    failed = sorted(name for name, check in checks.items() if not check["passed"])
    if not served_ok:
        failed.append("served_model")
    if passed != (not failed):
        raise _blocked(
            f"the TEI gate report is inconsistent: passed is {passed} but the failed checks are "
            f"{', '.join(failed) or 'none'}"
        )
    record: dict[str, Any] = {
        "report": _rel(gate_path),
        "report_sha256": sha256_file(gate_path),
        "passed": passed,
        "failed_checks": failed,
        "decision_file": None,
        "decision": None,
    }
    if passed:
        return GateOutcome(tuple(CONFIGURATIONS), {}, record)

    if not decision_path.exists():
        raise _blocked(_decision_missing(failed))
    decision = read_decision(decision_path)
    record["decision_file"] = _rel(decision_path)
    record["decision_sha256"] = sha256_file(decision_path)
    record["decision"] = {key: decision[key] for key in DECISION_KEYS}
    if decision["decision"] == "finding":
        if failed != [TITLE_CHECK]:
            raise _blocked(
                f"the TEI gate failed {', '.join(failed)}; a finding can cover only a "
                "failed check 5, "
                "so the vector rows cannot run. Record not_run instead (research D41)."
            )
        return GateOutcome(tuple(CONFIGURATIONS), {}, record)
    reason = f"TEI gate failed ({', '.join(failed)}); the owner recorded not_run (research D41)"
    not_run = {name: reason for name in VECTOR_CONFIGURATIONS}
    return GateOutcome(("bm25",), not_run, record)


# ---------------------------------------------------------------- the scorer and the questions


def load_scorer() -> Callable[..., float]:
    """Import the owner's recall@k scorer lazily. A missing module or function stops the run."""
    try:
        from eval.recall import recall_at_k
    except ImportError:
        raise _blocked(SCORER_MISSING) from None
    return recall_at_k


def load_questions(path: Path, listing_ids: set[str]) -> list[Question]:
    try:
        questions = read_questions(path, listing_ids=listing_ids)
    except QuestionFileError as error:
        lines = [f"the question file {_rel(path)} has {len(error.errors)} error(s):"]
        lines.extend(str(item) for item in error.errors)
        raise _failed("\n".join(lines)) from None
    except OSError as error:
        raise _failed(f"cannot read the question file {_rel(path)}: {error.strerror}") from None
    if not questions:
        raise _failed(f"the question file {_rel(path)} holds no questions")
    return questions


# ---------------------------------------------------------------- scoring


@dataclass(frozen=True)
class Scored:
    records: list[dict[str, Any]]
    answers: list[Answer]


def _checked_recall(value: object) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0.0 <= value <= 1.0
    ):
        raise ValueError(f"the scorer returned {value!r}, which is not a recall in [0, 1]")
    return float(value)


def score_configuration(
    searcher: Any,
    questions: Sequence[Question],
    configuration: str,
    rule: str,
    scorer: Callable[..., float],
    listings: Mapping[str, Mapping[str, Any]],
) -> Scored:
    """Retrieve, answer and score every question with one configuration.

    Any exception on any question stops the run. Recall is scored only for answerable questions;
    the scorer gets the top k of the retrieved list and k, with capped set as the owner's
    definition requires (research D33, D34).
    """
    records: list[dict[str, Any]] = []
    answers: list[Answer] = []
    for question in questions:
        try:
            retrieval = searcher.retrieve(configuration, question.question, DEFAULT_K)
            answer = compose(
                question.question,
                configuration,
                retrieval.ranked_ids,
                retrieval.filters,
                listings,
                rule,
            )
            recall = None
            if question.expected is not None:
                expected = frozenset(question.expected)
                recall = {
                    definition: {
                        str(k): _checked_recall(
                            scorer(
                                list(retrieval.ranked_ids[:k]),
                                expected,
                                k,
                                capped=capped,
                            )
                        )
                        for k in K_VALUES
                    }
                    for definition, capped in (("uncapped", False), ("capped", True))
                }
            supported = None if answer.no_match else is_supported(answer, listings)
        except Exception as error:
            raise _failed(
                f"{question.question_id} on {configuration} raised {type(error).__name__}: {error}"
            ) from error
        records.append(
            {
                "question_id": question.question_id,
                "question": question.question,
                "type": question.type,
                "phrasing": question.phrasing,
                "answerable": question.expected is not None,
                "expected": None if question.expected is None else sorted(question.expected),
                "retrieved": list(retrieval.ranked_ids),
                "recall": recall,
                "cited": list(answer.cited_ids),
                "no_match": answer.no_match,
                "supported": supported,
                "predicates_parsed": answer.predicates_parsed,
                "unchecked_phrases": list(answer.unchecked_phrases),
                "stale_mentions": list(answer.stale_mentions),
                "excluded_amenities": list(retrieval.filters.amenities_excluded),
                "fallback": retrieval.fallback,
            }
        )
        answers.append(answer)
    return Scored(records, answers)


def recall_figures(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Recall@k for answerable records, under both definitions (research D15, D19, D34).

    Each figure carries its n, a beta-on-sum interval (research D15), the count of questions with
    |E| > k (research D19) and, for uncapped recall, the mean ceiling beside it.
    """
    if not records:
        return {"n": 0, "uncapped": None, "capped": None}
    counts = [len(r["expected"]) for r in records]
    figures: dict[str, Any] = {"n": len(records)}
    for definition in ("uncapped", "capped"):
        per_k: dict[str, Any] = {}
        for k in K_VALUES:
            scores = [r["recall"][definition][str(k)] for r in records]
            low, high = beta_on_sum_ci(scores, alpha=ALPHA)
            figure: dict[str, Any] = {
                "n": len(scores),
                "mean": sum(scores) / len(scores),
                "ci_low": low,
                "ci_high": high,
                "count_over_k": count_over_k(counts, k),
            }
            if definition == "uncapped":
                figure["mean_ceiling"] = mean_ceiling(counts, k)
            per_k[str(k)] = figure
        figures[definition] = per_k
    return figures


def _primary(scored: Scored) -> Scored:
    """The primary rows only: those without a phrasing tag (research D38)."""
    keep = [i for i, record in enumerate(scored.records) if record["phrasing"] is None]
    return Scored([scored.records[i] for i in keep], [scored.answers[i] for i in keep])


def _configuration_figures(scored: Scored, listings: Mapping[str, Mapping[str, Any]]) -> dict:
    records = scored.records
    answerable = [r for r in records if r["answerable"]]
    counts = no_match_counts(
        [r["expected"] is None for r in records],
        [r["no_match"] for r in records],
    )
    no_match = {
        "counts": counts,
        "precision": rate_with_ci(counts["correct"], counts["given"]),
        "recall": rate_with_ci(counts["correct"], counts["expected"]),
        "answerable_attempt_rate": rate_with_ci(
            counts["attempted_answerable"], counts["answerable"]
        ),
    }
    supported, claims = supported_answers(scored.answers, listings)
    expected = [None if r["expected"] is None else frozenset(r["expected"]) for r in records]
    d26 = answer_figures(
        expected,
        [tuple(answer.cited_ids) for answer in scored.answers],
        [not answer.no_match for answer in scored.answers],
    )
    types = sorted({r["type"] for r in answerable})
    return {
        "run": True,
        "recall": recall_figures(answerable),
        "recall_by_type": {
            question_type: recall_figures([r for r in answerable if r["type"] == question_type])
            for question_type in types
        },
        "no_match": no_match,
        "supported_answers": {
            "supported": supported,
            "claim_making": claims,
            **rate_with_ci(supported, claims),
        },
        "answer_figures": {
            "counts": d26,
            "answered_hit_rate": rate_with_ci(d26["hits"], d26["answered"]),
        },
    }


def _paired_scores(a: Scored, b: Scored) -> tuple[list[str], list[float], list[float]]:
    """Recall@5, uncapped, for answerable questions without a phrasing tag, aligned by question."""
    by_id = {r["question_id"]: r for r in b.records}
    ids: list[str] = []
    scores_a: list[float] = []
    scores_b: list[float] = []
    for record in a.records:
        if not record["answerable"] or record["phrasing"] is not None:
            continue
        ids.append(record["question_id"])
        scores_a.append(record["recall"]["uncapped"][str(PRIMARY_K)])
        scores_b.append(by_id[record["question_id"]]["recall"]["uncapped"][str(PRIMARY_K)])
    return ids, scores_a, scores_b


def _not_run_pair(name_a: str, name_b: str, reason: str) -> dict[str, Any]:
    return {"id": f"{name_a}-vs-{name_b}", "run": False, "reason": reason}


def declared_comparisons(scored: Mapping[str, Scored], not_run: Mapping[str, str]) -> list[dict]:
    """The two declared paired comparisons with Holm over the family of two (research D15, D20).

    Each is a two-sided paired t-test on recall@5 differences, over answerable questions without a
    phrasing tag (research D38). A comparison is claimed only when its Holm-adjusted p is below
    alpha. If either member is not run, the whole family is recorded as not run.
    """
    rows: list[dict[str, Any]] = []
    for name_a, name_b in DECLARED_PAIRS:
        if name_a in not_run or name_b in not_run:
            reason = not_run.get(name_a) or not_run[name_b]
            rows.append(_not_run_pair(name_a, name_b, reason))
            continue
        ids, scores_a, scores_b = _paired_scores(scored[name_a], scored[name_b])
        if len(ids) < 2:
            rows.append(
                _not_run_pair(
                    name_a,
                    name_b,
                    "fewer than two answerable questions without a phrasing tag",
                )
            )
            continue
        comparison = paired_t_comparison(scores_a, scores_b, alpha=ALPHA)
        rows.append(
            {
                "id": f"{name_a}-vs-{name_b}",
                "run": True,
                "a": name_a,
                "b": name_b,
                "metric": f"recall@{PRIMARY_K}, uncapped",
                "n": comparison.n,
                "mean_diff": comparison.mean_diff,
                "ci_low_descriptive": comparison.ci_low,
                "ci_high_descriptive": comparison.ci_high,
                "p_raw": comparison.p_value,
                "wins_a": comparison.wins_a,
                "wins_b": comparison.wins_b,
                "ties": comparison.ties,
                "identical": comparison.identical,
                "constant_nonzero": comparison.constant_nonzero,
                "diffs": [x - y for x, y in zip(scores_a, scores_b, strict=True)],
            }
        )
    if all(row["run"] for row in rows):
        holm = holm_adjust([row["p_raw"] for row in rows])
        for index, row in enumerate(rows):
            other = rows[1 - index]["p_raw"]
            row["p_holm"] = holm[index]
            row["fragility_count"] = fragility_count(row["diffs"], [other], alpha=ALPHA)
            claimed = holm[index] < ALPHA and not row["identical"]
            winner = row["a"] if row["mean_diff"] > 0 else row["b"]
            loser = row["b"] if winner == row["a"] else row["a"]
            row["ordering_claimed"] = f"{winner} over {loser}" if claimed else None
    else:
        for row in rows:
            if row["run"]:
                row["run"] = False
                row["reason"] = "the other member of the declared family is not run"
                for key in ("diffs", "p_raw", "mean_diff", "n"):
                    row.pop(key, None)
    for row in rows:
        row.pop("diffs", None)
    return rows


def _descriptive_pair(
    scored: Mapping[str, Scored], not_run: Mapping[str, str], pair: tuple[str, str], label: str
) -> dict[str, Any]:
    """A paired t interval and counts on recall@5, descriptive only, outside the Holm family.

    The first name is the row being judged. ``questions_lost`` counts the questions on which it
    scored lower than the second name, ``questions_gained`` those on which it scored higher, and
    ``questions_tied`` those on which they scored the same.
    """
    name_a, name_b = pair
    if name_a in not_run or name_b in not_run:
        return _not_run_pair(name_a, name_b, not_run.get(name_a) or not_run[name_b])
    ids, scores_a, scores_b = _paired_scores(scored[name_a], scored[name_b])
    if len(ids) < 2:
        return _not_run_pair(
            name_a, name_b, "fewer than two answerable questions without a phrasing tag"
        )
    comparison = paired_t_comparison(scores_a, scores_b, alpha=ALPHA)
    return {
        "id": f"{name_a}-vs-{name_b}",
        "run": True,
        "label": label,
        "direction": f"{name_a} minus {name_b}",
        "metric": f"recall@{PRIMARY_K}, uncapped",
        "n": comparison.n,
        "mean_diff": comparison.mean_diff,
        "ci_low_descriptive": comparison.ci_low,
        "ci_high_descriptive": comparison.ci_high,
        "questions_lost": comparison.wins_b,
        "questions_gained": comparison.wins_a,
        "questions_tied": comparison.ties,
    }


def descriptive_comparison(scored: Mapping[str, Scored], not_run: Mapping[str, str]) -> dict:
    """1,024 against 256 dimensions: a paired t interval and counts only (research D17, D27)."""
    return _descriptive_pair(
        scored, not_run, DESCRIPTIVE_PAIR, "descriptive; not a decision (research D17, D27)"
    )


def descriptive_plural_comparison(scored: Mapping[str, Scored], not_run: Mapping[str, str]) -> dict:
    """Plural-only BM25 against plain BM25: a descriptive paired interval and counts (D22)."""
    return _descriptive_pair(
        scored,
        not_run,
        DESCRIPTIVE_PLURAL_PAIR,
        "descriptive; outside the Holm family; not a decision (research D22)",
    )


def descriptive_configuration_outputs(
    scored: Mapping[str, Scored],
    listings: Mapping[str, Mapping[str, Any]],
    not_run: Mapping[str, str],
) -> dict[str, Any]:
    """The plural-only row, scored like the four configurations on the primary rows, but outside
    the Holm family and outside every headline comparison (research D22)."""
    outputs: dict[str, Any] = {}
    for name in DESCRIPTIVE_CONFIGURATIONS:
        if name not in scored:
            outputs[name] = {"run": False, "reason": not_run.get(name, "not scored")}
            continue
        figures = _configuration_figures(_primary(scored[name]), listings)
        figures["recall_typo_terse_subgroup"] = recall_figures(
            [r for r in scored[name].records if r["answerable"] and r["phrasing"] is not None]
        )
        figures["label"] = "descriptive; outside the Holm family (research D22)"
        outputs[name] = figures
    return outputs


# ---------------------------------------------------------------- the detectable difference (D18)


SIMPSON_STEPS = 4000
BISECTION_STEPS = 60


def _normal_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def nct_two_sided_power(df: int, ncp: float, critical: float) -> float:
    """Return P(|T| > critical) for a non-central t with ``df`` degrees of freedom (research D18).

    T = (Z + ncp) / sqrt(V / df), with V chi-square on df degrees of freedom. The integral over V is
    Simpson's rule in w, with V = w * w; that substitution removes the density's singularity at 0
    when df = 1. The standard library has no non-central t. Checked on scratch files, not committed:
    this function agrees with scipy 1.7.3's nct to about 1e-6 on the plan's cells.
    """
    if df < 1:
        raise ValueError(f"df must be at least 1, got {df}")
    log_constant = -(df / 2.0) * math.log(2.0) - math.lgamma(df / 2.0)
    w_max = math.sqrt(df + 20.0 * math.sqrt(2.0 * df) + 60.0)
    step = w_max / SIMPSON_STEPS
    total = 0.0
    for i in range(SIMPSON_STEPS + 1):
        w = i * step
        if w == 0.0:
            density = math.sqrt(2.0 / math.pi) if df == 1 else 0.0
        else:
            density = math.exp(math.log(2.0) + (df - 1) * math.log(w) - 0.5 * w * w + log_constant)
        scale = w / math.sqrt(df)
        above = 1.0 - _normal_cdf(critical * scale - ncp)
        below = _normal_cdf(-critical * scale - ncp)
        weight = 1.0 if i in (0, SIMPSON_STEPS) else (4.0 if i % 2 else 2.0)
        total += weight * density * (above + below)
    return total * step / 3.0


def _ncp_for_power(df: int, critical: float, power: float) -> float:
    """Return the non-centrality at which the two-sided power reaches ``power``.

    The upper bound doubles until it reaches the power, so a small sample with a heavy tail is
    found rather than clipped. Bisection then narrows the bracket.
    """
    low, high = 0.0, 1.0
    while nct_two_sided_power(df, high, critical) < power:
        high *= 2.0
        if high > 1e6:
            raise ValueError(f"power {power} is not reached on {df} degrees of freedom")
    for _ in range(BISECTION_STEPS):
        mid = 0.5 * (low + high)
        if nct_two_sided_power(df, mid, critical) < power:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


@cache
def detectable_difference_points(n: int, alpha: float) -> float:
    """Return the smallest paired recall difference, in points, detectable with 80% power (D18).

    The test is a two-sided paired t on n answerable questions at ``alpha``, with an assumed SD of
    0.3 for the per-question differences. The critical value is the Student t quantile on n - 1
    degrees of freedom (eval.stats.t_ppf). Points are the difference times 100 on a 0 to 1 scale.
    """
    if n < 2:
        raise ValueError(f"need at least two questions, got {n}")
    critical = t_ppf(1.0 - 0.5 * alpha, n - 1)
    ncp = _ncp_for_power(n - 1, critical, DETECTABLE_POWER)
    return ncp * DETECTABLE_SD / math.sqrt(n) * 100.0


def detectable_difference_figures(answerable: int) -> dict[str, Any]:
    """The D18 row for the committed answerable count. It is computed from an assumed SD, not
    measured, and it covers primary rows only."""
    figures: dict[str, Any] = {
        "method": (
            "paired t, two-sided, 80% power, non-central t on n - 1 degrees of freedom "
            "(research D18)"
        ),
        "label": "computed from an assumed SD of 0.3, not measured",
        "sd_assumed": DETECTABLE_SD,
        "power": DETECTABLE_POWER,
        "answerable_primary": answerable,
    }
    if answerable < 2:
        figures.update(run=False, reason="fewer than two answerable primary questions")
        return figures
    steps = []
    for label, alpha in DETECTABLE_STEPS:
        points = detectable_difference_points(answerable, alpha)
        steps.append(
            {
                "step": label,
                "alpha": alpha,
                "points": points,
                "nothing_detectable_on_unit_scale": points > 100.0,
            }
        )
    figures.update(run=True, steps=steps)
    return figures


def parser_figures(
    records: Sequence[Mapping[str, Any]], *, with_no_match: bool = True
) -> dict[str, Any]:
    """Parsed-filter diagnostics (plan section 4; research D35). Parsing does not depend on the
    configuration, so the first configuration's records serve for all of them.

    The stress slice reports no answers, so it leaves out the no-match key (``with_no_match``
    false); the owner's set keeps it."""
    no_predicate = [r["question_id"] for r in records if not r["predicates_parsed"]]
    unchecked = {
        r["question_id"]: r["unchecked_phrases"] for r in records if r["unchecked_phrases"]
    }
    excluded = {
        r["question_id"]: r["excluded_amenities"] for r in records if r["excluded_amenities"]
    }
    figures: dict[str, Any] = {
        "questions": len(records),
        "no_predicate_fallback_count": len(no_predicate),
        "no_predicate_question_ids": no_predicate,
    }
    if with_no_match:
        figures["no_match_without_predicate_ids"] = [
            r["question_id"] for r in records if r["no_match"] and not r["predicates_parsed"]
        ]
    figures.update(
        {
            "questions_with_unchecked_phrases": len(unchecked),
            "unchecked_phrases_total": sum(len(phrases) for phrases in unchecked.values()),
            "unchecked_phrases": unchecked,
            "excluded_amenity_filters_total": sum(len(items) for items in excluded.values()),
            "questions_with_excluded_amenity_filter": len(excluded),
            "excluded_amenities": excluded,
        }
    )
    return figures


def appendix_f_figures(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Graph density and average query strength for the owner's set (research D43)."""
    qrels = {r["question_id"]: r["expected"] for r in records if r["answerable"]}
    density, strength = appendix_f(qrels)
    return {
        "queries": len(qrels),
        "graph_density": density,
        "average_query_strength": strength,
        "reported_by_others": PAPER_APPENDIX_F,
    }


# ---------------------------------------------------------------- the stress slice (plan section 4)


@dataclass(frozen=True)
class StressRow:
    query_id: str
    query: str
    n_amenities: int
    expected: frozenset[str]


def read_stress(
    path: Path, manifest_path: Path, listing_ids: set[str]
) -> tuple[list[StressRow], dict[str, Any]]:
    """Read the generated stress slice and check it against its manifest (research D9).

    A missing file, or one whose SHA-256 is not the manifest's, blocks the run. A row with a
    repeated or empty ID, no query, an amenity count outside 1 to 3 or not matching its amenity
    list, an empty expected set or an unknown listing ID fails the run and names the row. An
    empty expected set gets no rule of its own (plan section 4).
    """
    if not path.exists():
        raise _blocked(f"the stress slice {_rel(path)} is missing; see data/stress/")
    if not manifest_path.exists():
        raise _blocked(f"the stress manifest {_rel(manifest_path)} is missing")
    manifest = _read_json_object(manifest_path, "stress manifest")
    file_sha = sha256_file(path)
    listed = manifest.get("sha256")
    listed_sha = listed.get("stress_slice.csv") if isinstance(listed, dict) else None
    if listed_sha != file_sha:
        raise _blocked(
            f"{_rel(path)} does not match the SHA-256 that {_rel(manifest_path)} lists for it; "
            "the file changed without its manifest"
        )
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None or tuple(reader.fieldnames) != STRESS_COLUMNS:
                raise _failed(f"{_rel(path)} must have the columns {', '.join(STRESS_COLUMNS)}")
            raw_rows = list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise _failed(
            f"cannot read the stress slice {_rel(path)}: {type(error).__name__}"
        ) from None
    rows: list[StressRow] = []
    problems: list[str] = []
    seen: set[str] = set()
    for line, raw in enumerate(raw_rows, start=2):
        query_id = (raw.get("query_id") or "").strip()
        where = query_id or f"line {line}"
        if not query_id:
            problems.append(f"{where}: query_id is empty")
        elif query_id in seen:
            problems.append(f"{where}: query_id repeats")
        seen.add(query_id)
        query = (raw.get("query") or "").strip()
        if not query:
            problems.append(f"{where}: query is empty")
        count_text = (raw.get("n_amenities") or "").strip()
        if count_text not in {str(n) for n in STRESS_CONJUNCTS}:
            problems.append(f"{where}: n_amenities must be 1, 2 or 3, got {count_text!r}")
            continue
        count = int(count_text)
        amenities = [a for a in (raw.get("amenities") or "").split(";") if a.strip()]
        if len(amenities) != count:
            problems.append(f"{where}: {len(amenities)} amenities for n_amenities {count}")
        ids = [i.strip() for i in (raw.get("expected_listing_ids") or "").split(";") if i.strip()]
        if not ids:
            problems.append(f"{where}: the expected set is empty, so the run stops")
            continue
        unknown = sorted(set(ids) - listing_ids)
        if unknown:
            problems.append(f"{where}: unknown listing IDs {', '.join(unknown)}")
        rows.append(StressRow(query_id, query, count, frozenset(ids)))
    if problems:
        lines = [f"the stress slice {_rel(path)} has {len(problems)} problem(s):"]
        lines.extend(problems)
        raise _failed("\n".join(lines))
    if not rows:
        raise _failed(f"the stress slice {_rel(path)} holds no rows")
    info = {
        "label": STRESS_LABEL,
        "file": _rel(path),
        "sha256": file_sha,
        "manifest_file": _rel(manifest_path),
        "manifest_sha256": sha256_file(manifest_path),
        "rows": len(rows),
    }
    return rows, info


def score_stress(
    searcher: Any, rows: Sequence[StressRow], configuration: str, scorer: Callable[..., float]
) -> list[dict[str, Any]]:
    """Retrieve the top k for every stress row and score recall at 1, 3 and 5, both definitions.

    The parser diagnostics come from each row's parsed filters, which compose() copies unchanged
    into its answer (src/answer/template.py), so no answer is composed here. Any error stops the run
    and names the row.
    """
    records: list[dict[str, Any]] = []
    for row in rows:
        try:
            retrieval = searcher.retrieve(configuration, row.query, DEFAULT_K)
            recall = {
                definition: {
                    str(k): _checked_recall(
                        scorer(list(retrieval.ranked_ids[:k]), row.expected, k, capped=capped)
                    )
                    for k in K_VALUES
                }
                for definition, capped in (("uncapped", False), ("capped", True))
            }
        except Exception as error:
            raise _failed(
                f"{row.query_id} on {configuration} raised {type(error).__name__}: {error}"
            ) from error
        records.append(
            {
                "question_id": row.query_id,
                "question": row.query,
                "n_amenities": row.n_amenities,
                "answerable": True,
                "expected": sorted(row.expected),
                "retrieved": list(retrieval.ranked_ids),
                "recall": recall,
                "predicates_parsed": retrieval.filters.has_predicates,
                "unchecked_phrases": list(retrieval.filters.unmapped),
                "excluded_amenities": list(retrieval.filters.amenities_excluded),
                "fallback": retrieval.fallback,
            }
        )
    return records


def stress_outputs(
    stress_scored: Mapping[str, list[dict[str, Any]]],
    stress_info: Mapping[str, Any],
    gate: GateOutcome,
) -> dict[str, Any]:
    """Recall by number of conjuncts for each configuration, with the parser diagnostics and the
    Appendix F metrics of the stress qrels. Every figure carries the generated-from-templates label
    and none enters a headline, a comparison or an answer figure (research D9, D19)."""
    configurations: dict[str, Any] = {}
    for name in (*CONFIGURATIONS, *DESCRIPTIVE_CONFIGURATIONS):
        if name not in stress_scored:
            configurations[name] = {
                "run": False,
                "label": STRESS_LABEL,
                "reason": gate.not_run.get(name, "not scored"),
            }
            continue
        records = stress_scored[name]
        configurations[name] = {
            "run": True,
            "label": STRESS_LABEL,
            "all": recall_figures(records),
            "by_conjunct": {
                str(n): recall_figures([r for r in records if r["n_amenities"] == n])
                for n in STRESS_CONJUNCTS
            },
        }
    first = next(iter(stress_scored.values()))
    return {
        **stress_info,
        "notice": STRESS_NOTICE,
        "configurations": configurations,
        "parser": parser_figures(first, with_no_match=False),
        "appendix_f": appendix_f_figures(first),
        "per_item": {name: stress_scored[name] for name in stress_scored},
    }


def build_outputs(
    *,
    rule: str,
    run_id: str,
    command: str,
    questions: Sequence[Question],
    listings: Mapping[str, Mapping[str, Any]],
    scored: Mapping[str, Scored],
    stress_scored: Mapping[str, list[dict[str, Any]]],
    stress_info: Mapping[str, Any],
    gate: GateOutcome,
    hashes: Mapping[str, str | None],
    questions_path: Path,
    git: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compute every figure in memory; nothing is written here."""
    not_run = dict(gate.not_run)
    # Headline figures use the primary rows only. Typo and terse rows are a described subgroup
    # (research D38), so they never enter a headline figure, a no-match count or a supported rate.
    primary = {name: _primary(scored[name]) for name in scored}
    configurations: dict[str, Any] = {}
    for name in CONFIGURATIONS:
        if name in scored:
            figures = _configuration_figures(primary[name], listings)
            figures["recall_typo_terse_subgroup"] = recall_figures(
                [r for r in scored[name].records if r["answerable"] and r["phrasing"] is not None]
            )
            configurations[name] = figures
        else:
            configurations[name] = {"run": False, "reason": not_run.get(name, "not scored")}
    first = primary[next(iter(scored))].records
    answerable = [r for r in first if r["answerable"]]
    results: dict[str, Any] = {
        "notice": NOTICE,
        "question_count": len(questions),
        "primary_count": len(first),
        "phrased_count": len(questions) - len(first),
        "answerable_count": len(answerable),
        "no_match_count": len(first) - len(answerable),
        "phrasing_counts": {
            tag: sum(1 for q in questions if q.phrasing == tag) for tag in ("typo", "terse")
        },
        "gate": gate.record,
        "configurations": configurations,
        "declared_comparisons": declared_comparisons(scored, not_run),
        "descriptive_comparison": descriptive_comparison(scored, not_run),
        "descriptive_configurations": descriptive_configuration_outputs(scored, listings, not_run),
        "descriptive_plural_comparison": descriptive_plural_comparison(scored, not_run),
        "detectable_difference": detectable_difference_figures(len(answerable)),
        "parser": parser_figures(first),
        "appendix_f": appendix_f_figures(first),
        "stress_slice": stress_outputs(stress_scored, stress_info, gate),
        "per_item": {name: scored[name].records for name in scored},
    }
    declarations: dict[str, Any] = {
        "notice": NOTICE,
        "run_id": run_id,
        "command": command,
        "cited_set_rule": rule,
        "cited_set_rule_source": "declared on the command line before the run (research D26, D40)",
        "answer_top_k": DEFAULT_K,
        "k_values": list(K_VALUES),
        "primary_metric": f"recall@{PRIMARY_K}, uncapped (research D34)",
        "secondary_metric": "capped recall at every k, never a decision (research D34)",
        "recall_scorer": {
            "file": _rel(SCORER_FILE),
            "sha256": sha256_file(SCORER_FILE) if SCORER_FILE.exists() else None,
            "function": "recall_at_k",
        },
        "population": {
            "recall": "answerable questions (research D33)",
            "no_match": "all questions (plan section 4)",
            "declared_comparisons": "answerable questions without a phrasing tag (research D38)",
            "descriptive_plural": (
                "as the declared comparisons, outside the Holm family (research D22)"
            ),
            "stress_slice": (
                "every generated row: recall and parser diagnostics only, with no answer and no "
                "no-match figure (plan section 4)"
            ),
        },
        "uncertainty": {
            "single_system_recall": "beta-on-sum interval, 95% (research D15)",
            "proportions": "Clopper-Pearson, 95% (research D16)",
            "paired": (
                "two-sided paired t, Holm over the declared family of two, alpha 0.05 "
                "(research D15)"
            ),
            "fragility": "fragility count per declared comparison (research D20)",
            "detectable_difference": (
                "paired t, 80% power, assumed SD 0.3, never measured (research D18)"
            ),
            "seeds": "none: no resampling, so no seed (research D15)",
        },
        "configurations": {
            "run": [name for name in CONFIGURATIONS if name in scored],
            "not_run": {
                name: not_run.get(name, "not scored")
                for name in CONFIGURATIONS
                if name not in scored
            },
            "descriptive_run": [name for name in DESCRIPTIVE_CONFIGURATIONS if name in scored],
            "extra_rows_not_run": ["embedding-linking row (research D23)"],
        },
        "gate": gate.record,
        "data": {
            "questions_file": _rel(questions_path),
            "questions_sha256": hashes["questions"],
            "question_count": len(questions),
            "listings_file": _rel(LISTINGS_PATH),
            "listings_sha256": hashes["listings"],
            "listing_count": len(listings),
            "vector_cache_file": _rel(CACHE_PATH),
            "vector_cache_sha256": hashes["vector_cache"],
            "stress_slice_file": stress_info["file"],
            "stress_slice_sha256": stress_info["sha256"],
            "stress_manifest_file": stress_info["manifest_file"],
            "stress_manifest_sha256": stress_info["manifest_sha256"],
            "stress_rows": stress_info["rows"],
        },
        "stress_slice": {"label": STRESS_LABEL, "notice": STRESS_NOTICE},
        "model": {"model_id": MODEL_ID, "revision": MODEL_REVISION, "tei_image": TEI_IMAGE},
        "software": {
            "python": sys.version.split()[0],
            "psycopg": version("psycopg"),
            "httpx": version("httpx"),
            "pgvector": version("pgvector"),
        },
        "hardware": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
        },
        "git": dict(git),
    }
    return results, declarations


# ---------------------------------------------------------------- writing and the summary


def _fmt(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.3f}"


def _interval(rate: Mapping[str, Any]) -> str:
    if rate.get("rate") is None:
        return f"n/a (0 of {rate['trials']})"
    return (
        f"{rate['successes']} of {rate['trials']} = {_fmt(rate['rate'])} "
        f"[{_fmt(rate['ci_low'])}, {_fmt(rate['ci_high'])}]"
    )


def _configurations_text(declarations: Mapping[str, Any]) -> str:
    config = declarations["configurations"]
    run = ", ".join(config["run"]) or "none"
    not_run = "; ".join(f"{name} ({reason})" for name, reason in config["not_run"].items())
    descriptive = ", ".join(config["descriptive_run"]) or "none"
    return (
        f"Configurations run: {run}. Not run: {not_run or 'none'}. "
        f"Descriptive rows run: {descriptive}."
    )


def _fragility_text(value: int | None) -> str:
    return "not reached" if value is None else str(value)


def _exact(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.6f}"


def _descriptive_line(row: Mapping[str, Any]) -> str:
    if not row["run"]:
        return f"- {row['id']} (descriptive): not run, {row['reason']}"
    return (
        f"- {row['id']} ({row['direction']}; {row['label']}): mean difference "
        f"{_fmt(row['mean_diff'])} [{_fmt(row['ci_low_descriptive'])}, "
        f"{_fmt(row['ci_high_descriptive'])}]; of {row['n']} questions, "
        f"lost {row['questions_lost']}, gained {row['questions_gained']}, "
        f"tied {row['questions_tied']}."
    )


def _detectable_text(figures: Mapping[str, Any]) -> str:
    if not figures["run"]:
        return f"not run: {figures['reason']}"
    parts = []
    for step in figures["steps"]:
        if step["nothing_detectable_on_unit_scale"]:
            value = "nothing detectable on a 0 to 1 scale"
        else:
            value = f"{step['points']:.1f} points"
        parts.append(f"{value} at {step['step']} (alpha {step['alpha']})")
    return "; ".join(parts)


def _recall_rows(label: str, block: Mapping[str, Any]) -> list[str]:
    if not block["run"]:
        return [f"| {label} | not run: {block['reason']} | | | | | |"]
    rows = []
    for k in K_VALUES:
        unc = block["recall"]["uncapped"][str(k)]
        cap = block["recall"]["capped"][str(k)]
        rows.append(
            f"| {label} | {k} | {_fmt(unc['mean'])} "
            f"[{_fmt(unc['ci_low'])}, {_fmt(unc['ci_high'])}] "
            f"| {_fmt(unc['mean_ceiling'])} | {unc['count_over_k']} | "
            f"{_fmt(cap['mean'])} "
            f"[{_fmt(cap['ci_low'])}, {_fmt(cap['ci_high'])}] | {unc['n']} |"
        )
    return rows


def _stress_rows(label: str, block: Mapping[str, Any]) -> list[str]:
    """Recall by number of conjuncts, then all rows. An empty cell is n/a, never zero."""
    if not block["run"]:
        return [f"| {label} | not run: {block['reason']} | | | | | | |"]
    cells = [(str(n), block["by_conjunct"][str(n)]) for n in STRESS_CONJUNCTS]
    cells.append(("all", block["all"]))
    rows = []
    for k in K_VALUES:
        for cell, figure in cells:
            if figure["uncapped"] is None:
                rows.append(f"| {label} | {k} | {cell} | n/a (0 rows) | n/a | n/a | n/a | 0 |")
                continue
            unc = figure["uncapped"][str(k)]
            cap = figure["capped"][str(k)]
            rows.append(
                f"| {label} | {k} | {cell} | {_fmt(unc['mean'])} "
                f"[{_fmt(unc['ci_low'])}, {_fmt(unc['ci_high'])}] "
                f"| {_fmt(unc['mean_ceiling'])} | {unc['count_over_k']} | "
                f"{_fmt(cap['mean'])} [{_fmt(cap['ci_low'])}, {_fmt(cap['ci_high'])}] "
                f"| {unc['n']} |"
            )
    return rows


def render_summary(run_id: str, results: Mapping[str, Any], declarations: Mapping[str, Any]) -> str:
    lines = [
        f"# Evaluation run {run_id}",
        "",
        NOTICE,
        "",
        f"Primary questions: {results['primary_count']} ({results['answerable_count']} answerable, "
        f"{results['no_match_count']} NO_MATCH). Typo and terse rows: {results['phrased_count']}, "
        "reported as a subgroup (research D38). Cited-set rule: "
        f"{declarations['cited_set_rule']}, declared before the run. "
        "Primary metric: recall@5, uncapped (research D34).",
        "",
        f"TEI gate: {'passed' if results['gate']['passed'] else 'failed'}; failed checks "
        f"{', '.join(results['gate']['failed_checks']) or 'none'}; decision "
        f"{(results['gate']['decision'] or {}).get('decision', 'not needed')}.",
        "",
        "## Recall@k over answerable questions",
        "",
        "| Configuration | k | Uncapped mean [95% interval] | Mean ceiling | "
        "Questions with \\|E\\| > k | Capped mean [95% interval] | n |",
        "|---|---|---|---|---|---|---|",
    ]
    named = [
        *results["configurations"].items(),
        *(
            (f"{name} (descriptive, research D22)", block)
            for name, block in results["descriptive_configurations"].items()
        ),
    ]
    for label, block in named:
        lines.extend(_recall_rows(label, block))
    lines += ["", "## No-match and answers", ""]
    for label, block in named:
        if not block["run"]:
            continue
        nm = block["no_match"]
        lines.append(f"- {label}, no-match precision: {_interval(nm['precision'])}")
        lines.append(f"- {label}, no-match recall: {_interval(nm['recall'])}")
        lines.append(
            f"- {label}, answerable attempt rate: {_interval(nm['answerable_attempt_rate'])}"
        )
        lines.append(f"- {label}, supported answers: {_interval(block['supported_answers'])}")
    lines += ["", "## Paired comparisons (recall@5, uncapped)", ""]
    for row in results["declared_comparisons"]:
        if not row["run"]:
            lines.append(f"- {row['id']}: not run, {row['reason']}")
            continue
        claim = row["ordering_claimed"] or "no ordering claimed"
        lines.append(
            f"- {row['id']}: mean difference {_fmt(row['mean_diff'])} "
            f"[{_fmt(row['ci_low_descriptive'])}, "
            f"{_fmt(row['ci_high_descriptive'])}] (descriptive), "
            f"n {row['n']}, Holm p {_fmt(row['p_holm'])}, "
            f"fragility {_fragility_text(row['fragility_count'])}; {claim}."
        )
    lines.append(_descriptive_line(results["descriptive_comparison"]))
    lines.append(_descriptive_line(results["descriptive_plural_comparison"]))
    detectable = results["detectable_difference"]
    lines += [
        "",
        "## Detectable difference (research D18)",
        "",
        f"- At {detectable['answerable_primary']} answerable primary questions: "
        f"{_detectable_text(detectable)}. Computed from an assumed SD of {DETECTABLE_SD}, not "
        "measured.",
    ]
    stress = results["stress_slice"]
    lines += [
        "",
        f"## Stress slice ({STRESS_LABEL}; not headline evidence, research D9)",
        "",
        f"{stress['notice']} Rows: {stress['rows']}. File {stress['file']}, SHA-256 "
        f"{stress['sha256']}; manifest {stress['manifest_file']}, SHA-256 "
        f"{stress['manifest_sha256']}.",
        "",
        "| Configuration | k | Conjuncts | Uncapped mean [95% interval] | Mean ceiling | "
        "Questions with \\|E\\| > k | Capped mean [95% interval] | n |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, block in stress["configurations"].items():
        label = f"{name} (generated from templates"
        if name in DESCRIPTIVE_CONFIGURATIONS:
            label += "; descriptive, research D22"
        lines.extend(_stress_rows(label + ")", block))
    stress_parser = stress["parser"]
    stress_f = stress["appendix_f"]
    owner = results["parser"]
    owner_f = results["appendix_f"]
    lines += [
        "",
        "## Parsed-filter diagnostics and Appendix F",
        "",
        "| Set | Questions | No predicate parsed (fallback) | Unmapped phrases | "
        "Excluded-amenity filters | Graph density | Average query strength |",
        "|---|---|---|---|---|---|---|",
        f"| Owner's set, primary rows | {owner['questions']} | "
        f"{owner['no_predicate_fallback_count']} | {owner['unchecked_phrases_total']} | "
        f"{owner['excluded_amenity_filters_total']} | {_exact(owner_f['graph_density'])} | "
        f"{_exact(owner_f['average_query_strength'])} |",
        f"| Stress slice ({STRESS_LABEL}) | {stress_parser['questions']} | "
        f"{stress_parser['no_predicate_fallback_count']} | "
        f"{stress_parser['unchecked_phrases_total']} | "
        f"{stress_parser['excluded_amenity_filters_total']} | "
        f"{_exact(stress_f['graph_density'])} | {_exact(stress_f['average_query_strength'])} |",
    ]
    for name in ("LIMIT", "NQ", "FollowIR Core17"):
        paper = PAPER_APPENDIX_F[name]
        lines.append(
            f"| Paper: {name} (reported by Weller et al., Appendix F, Table 2; not computed "
            f"here) | n/a | n/a | n/a | n/a | {_exact(paper['graph_density'])} | "
            f"{_exact(paper['average_query_strength'])} |"
        )
    lines += [
        "",
        "## Limits",
        "",
        "- The listings and questions are invented, and this run is one set of "
        f"{results['question_count']} questions on one machine.",
        "- The result is repeatable on one machine, not reproducible everywhere (research D5).",
        f"- {_configurations_text(declarations)} No reranker, no LIMIT-small and no "
        "embedding-linking row was run here.",
        "- The stress slice is generated from templates and favours parsed filters by "
        "construction (research D9, C4), so it is reported apart from the owner's set.",
        "- The answer check measures fidelity to stored values, not helpfulness "
        "or wording (research D13).",
        "- A difference smaller than the item count can detect cannot be claimed (plan section 4).",
        "",
    ]
    return "\n".join(lines)


def write_run(runs_dir: Path, run_id: str, files: Mapping[str, str]) -> Path:
    """Write the run folder in one step: stage in a temporary folder, then rename it into place."""
    run_dir = runs_dir / run_id
    if run_dir.exists():
        raise _blocked(
            f"{_rel(run_dir)} already exists; committed runs are never overwritten. "
            "Choose another --run-id."
        )
    runs_dir.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".staging-{run_id}-", dir=runs_dir))
    try:
        for name, text in files.items():
            (staging / name).write_text(text, encoding="utf-8", newline="\n")
        staging.rename(run_dir)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return run_dir


def _json_text(payload: Mapping[str, Any]) -> str:
    return json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def git_state() -> dict[str, Any]:
    """The commit the run came from, and whether the working tree differs from it."""

    def run_git(*args: str) -> str | None:
        try:
            result = subprocess.run(
                ["git", *args],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=True,
            )
        except OSError, subprocess.CalledProcessError:
            return None
        return result.stdout

    commit = run_git("rev-parse", "HEAD")
    status = run_git("status", "--porcelain")
    if commit is None or status is None:
        return {"commit": None, "dirty": None, "dirty_entries": None, "reason": "git unavailable"}
    entries = [line for line in status.splitlines() if line.strip()]
    return {"commit": commit.strip(), "dirty": bool(entries), "dirty_entries": len(entries)}


# ---------------------------------------------------------------- the two phases


@contextmanager
def database_searcher(
    listings: Sequence[Mapping[str, Any]],
    cache: VectorCache,
    configurations: Sequence[str],
) -> Iterator[Searcher]:
    """Open the database named by DATABASE_URL and check it holds the committed listings and,
    for the configurations that need them, their vectors. The URL is never printed."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise _blocked("DATABASE_URL is not set; copy .env.example to .env and set it")
    try:
        connection = psycopg.connect(url)
    except psycopg.Error:
        raise _blocked("could not connect to the database named by DATABASE_URL") from None
    with connection:
        try:
            stored = connection.execute("SELECT listing_id, status, stale FROM listings").fetchall()
        except psycopg.Error:
            raise _blocked("the listings table cannot be read; run python -m src.db.load") from None
        expected = {(r["listing_id"], r["status"], r["stale"]) for r in listings}
        if len(stored) != len(listings) or {tuple(row) for row in stored} != expected:
            raise _blocked(
                "the listings table does not match data/listings/listings.jsonl; "
                "run python -m src.db.load"
            )
        try:
            if "vector-1024" in configurations or "parsed" in configurations:
                vector.require_vectors(connection, FULL_DIM)
            if "vector-256" in configurations:
                vector.require_vectors(connection, SHORT_DIM)
        except MissingVectorsError as error:
            raise _blocked(str(error)) from None
        yield Searcher(connection, listings, cache, None)


def _embed_queries(
    labelled: Sequence[tuple[str, str]],
    *,
    cache_path: Path,
    tei_url: str,
    transport: httpx.BaseTransport | None = None,
) -> tuple[int, VectorCache]:
    """Embed each (label, query input) through TEI, cache the vectors and save the cache.

    The served model is checked before any vector is embedded, so a vector from another model is
    never cached (research D21). Returns the number of new vectors and the cache.
    """
    cache = VectorCache(cache_path)
    client = TeiClient(tei_url, transport=transport)
    try:
        try:
            healthy = client.health()
            served = client.info() if healthy else {}
        except httpx.HTTPError:
            healthy, served = False, {}
        if not healthy:
            raise _blocked(
                f"TEI at {tei_url} is not reachable or not healthy; start the tei service"
            )
        if served.get("model_id") != MODEL_ID or served.get("model_sha") != MODEL_REVISION:
            raise _failed(
                f"TEI serves {served.get('model_id')} at {served.get('model_sha')}, not the pinned "
                f"{MODEL_ID} at {MODEL_REVISION}; its vectors would be from another model"
            )
        new = 0
        for label, text in labelled:
            if text not in cache:
                new += 1
            try:
                cache.embed(text, client)
            except EmbeddingError as error:
                raise _failed(f"{label}: {error}") from None
    finally:
        client.close()
    if cache.dirty:
        cache.save()
    return new, cache


def embed_phase(
    *,
    questions_path: Path,
    cache_path: Path,
    tei_url: str,
    transport: httpx.BaseTransport | None = None,
) -> str:
    """Embed every question's query vector through TEI and save the cache."""
    listing_ids = {row["listing_id"] for row in read_listings()}
    questions = load_questions(questions_path, listing_ids)
    new, cache = _embed_queries(
        [(question.question_id, query_input(question.question)) for question in questions],
        cache_path=cache_path,
        tei_url=tei_url,
        transport=transport,
    )
    return (
        f"embedded {len(questions)} query vectors ({new} new); "
        f"cache {_rel(cache_path)} has {len(cache)} vectors"
    )


def embed_stress_phase(
    *,
    stress_path: Path,
    manifest_path: Path,
    cache_path: Path,
    tei_url: str,
    transport: httpx.BaseTransport | None = None,
) -> str:
    """Embed the query vector of every stress-slice row through TEI and save the cache (D9).

    It needs TEI_URL and the stress slice, not the owner's question file. It writes into the same
    cache, under the same model check, so the scoring phase reads both from one place.
    """
    listing_ids = {row["listing_id"] for row in read_listings()}
    rows, _ = read_stress(stress_path, manifest_path, listing_ids)
    new, cache = _embed_queries(
        [(row.query_id, query_input(row.query)) for row in rows],
        cache_path=cache_path,
        tei_url=tei_url,
        transport=transport,
    )
    return (
        f"embedded {len(rows)} stress query vectors ({new} new); "
        f"cache {_rel(cache_path)} has {len(cache)} vectors"
    )


def score_phase(
    *,
    rule: str,
    run_id: str | None,
    questions_path: Path,
    gate_path: Path,
    decision_path: Path,
    runs_dir: Path,
    cache_path: Path,
    scorer: Callable[..., float] | None,
    searcher_factory: Callable[..., Any] | None,
    command: str,
    stress_path: Path = STRESS_PATH,
    stress_manifest_path: Path = STRESS_MANIFEST_PATH,
) -> str:
    listings_rows = read_listings()
    listings = {row["listing_id"]: row for row in listings_rows}
    questions = load_questions(questions_path, set(listings))
    if sum(1 for q in questions if q.answerable and q.phrasing is None) < 2:
        raise _failed(
            "at least two answerable primary questions (no phrasing tag) are needed: a recall "
            "interval and Appendix F's graph density are undefined for fewer"
        )
    stress_rows, stress_info = read_stress(stress_path, stress_manifest_path, set(listings))
    scorer = scorer if scorer is not None else load_scorer()
    gate = resolve_gate(gate_path, decision_path)
    qhash = sha256_file(questions_path)
    run_id = run_id or f"{rule}-{qhash[:12]}"
    if not RUN_ID_PATTERN.fullmatch(run_id):
        raise _blocked(f"run id {run_id!r} must use letters, digits, dots, dashes or underscores")
    if (runs_dir / run_id).exists():
        raise _blocked(
            f"{_rel(runs_dir / run_id)} already exists; committed runs are never overwritten. "
            "Choose another --run-id."
        )
    cache = VectorCache(cache_path)
    # The descriptive plural row needs no vectors, so it runs whatever the gate decides (D22).
    configurations = (*gate.configurations, *DESCRIPTIVE_CONFIGURATIONS)
    if any(name in VECTOR_CONFIGURATIONS for name in configurations):
        missing = [q.question_id for q in questions if query_input(q.question) not in cache]
        if missing:
            raise _blocked(
                f"{len(missing)} questions have no cached query vector (first: {missing[0]}); "
                "run python -m eval.run --embed with TEI_URL set first"
            )
        missing_stress = [
            row.query_id for row in stress_rows if query_input(row.query) not in cache
        ]
        if missing_stress:
            raise _blocked(
                f"{len(missing_stress)} stress queries have no cached query vector (first: "
                f"{missing_stress[0]}); run python -m eval.run --embed-stress with TEI_URL set "
                "first"
            )
    factory = searcher_factory if searcher_factory is not None else database_searcher
    scored: dict[str, Scored] = {}
    stress_scored: dict[str, list[dict[str, Any]]] = {}
    with factory(listings_rows, cache, configurations) as searcher:
        for name in configurations:
            scored[name] = score_configuration(searcher, questions, name, rule, scorer, listings)
        # The stress slice is scored after the owner's set, with the same configurations.
        for name in configurations:
            stress_scored[name] = score_stress(searcher, stress_rows, name, scorer)
    hashes = {
        "questions": qhash,
        "listings": sha256_file(LISTINGS_PATH),
        "vector_cache": sha256_file(cache_path) if cache_path.exists() else None,
    }
    results, declarations = build_outputs(
        rule=rule,
        run_id=run_id,
        command=command,
        questions=questions,
        listings=listings,
        scored=scored,
        stress_scored=stress_scored,
        stress_info=stress_info,
        gate=gate,
        hashes=hashes,
        questions_path=questions_path,
        git=git_state(),
    )
    files = {
        "declarations.json": _json_text(declarations),
        "results.json": _json_text(results),
        "summary.md": render_summary(run_id, results, declarations),
    }
    run_dir = write_run(runs_dir, run_id, files)
    return f"wrote {_rel(run_dir)} ({', '.join(files)})"


def main(
    argv: Sequence[str] | None = None,
    *,
    questions_path: Path = QUESTIONS_PATH,
    gate_path: Path = GATE_REPORT_PATH,
    decision_path: Path = DECISION_PATH,
    runs_dir: Path = RUNS_DIR,
    cache_path: Path = CACHE_PATH,
    scorer: Callable[..., float] | None = None,
    searcher_factory: Callable[..., Any] | None = None,
    stress_path: Path = STRESS_PATH,
    stress_manifest_path: Path = STRESS_MANIFEST_PATH,
) -> int:
    """Run one phase. Returns 0 on success, 1 on a failure and 2 when the run is blocked."""
    parser = argparse.ArgumentParser(
        description="Evaluate the owner's question set (plan section 4; eval-results skill)."
    )
    phase = parser.add_mutually_exclusive_group(required=True)
    phase.add_argument(
        "--embed", action="store_true", help="embed query vectors through TEI and save the cache"
    )
    phase.add_argument(
        "--embed-stress",
        action="store_true",
        help="embed the stress slice's query vectors through TEI into the same cache",
    )
    phase.add_argument(
        "--cited-set-rule",
        choices=CITED_SET_RULES,
        help="score the gate-allowed configurations with this declared cited-set rule",
    )
    parser.add_argument(
        "--run-id",
        help=(
            "folder name under eval/runs/ (default: the rule and the first 12 hex digits "
            "of the question file's SHA-256)"
        ),
    )
    args = parser.parse_args(argv)
    embedding = args.embed or args.embed_stress
    if embedding and args.run_id:
        parser.error("--run-id applies only to scoring")
    command = "python -m eval.run " + " ".join(argv if argv is not None else sys.argv[1:])
    try:
        if embedding:
            tei_url = os.environ.get("TEI_URL")
            if not tei_url:
                raise _blocked("TEI_URL is not set; see .env.example")
            if args.embed:
                message = embed_phase(
                    questions_path=questions_path,
                    cache_path=cache_path,
                    tei_url=tei_url,
                )
            else:
                message = embed_stress_phase(
                    stress_path=stress_path,
                    manifest_path=stress_manifest_path,
                    cache_path=cache_path,
                    tei_url=tei_url,
                )
            print(message)
            return 0
        print(
            score_phase(
                rule=args.cited_set_rule,
                run_id=args.run_id,
                questions_path=questions_path,
                gate_path=gate_path,
                decision_path=decision_path,
                runs_dir=runs_dir,
                cache_path=cache_path,
                scorer=scorer,
                searcher_factory=searcher_factory,
                command=command,
                stress_path=stress_path,
                stress_manifest_path=stress_manifest_path,
            )
        )
        return 0
    except RunStopped as stop:
        print(stop.message, file=sys.stderr)
        return stop.code


if __name__ == "__main__":
    raise SystemExit(main())
