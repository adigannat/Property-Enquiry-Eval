"""The property-enquiry API over the invented listings.

``POST /ask`` answers one enquiry with the product configuration (parsed filters, ranked by vector
similarity) or a named one, citing listing IDs or saying no listing matches. ``GET /health``
returns 200 only when the database has every listing with its vectors and TEI is healthy.

Run ``uvicorn src.api.app:app`` with DATABASE_URL and TEI_URL set. Requests are served one at a
time: TEI then never batches two inputs together (research D21), and the one database connection
is never shared between threads. Every phrase the parser cannot map is appended to the file named
by ``UNMAPPED_LOG`` (default ``logs/unmapped.jsonl``, ignored by Git) and echoed to the console
(research D23).
"""

import json
import logging
import os
import threading
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.embeddings import EmbeddingError, TeiClient, VectorCache
from src.listings import REPO_ROOT, read_listings
from src.retrieval.vector import MissingVectorsError
from src.search import PRODUCT_CONFIGURATION, Searcher

log = logging.getLogger("property_enquiry.api")
unmapped_log = logging.getLogger("property_enquiry.unmapped")

UNMAPPED_LOG_DEFAULT = REPO_ROOT / "logs" / "unmapped.jsonl"
UNMAPPED_NOTICE = "Questions to an invented-listing prototype; no real property is described."

Configuration = Literal["bm25", "vector-1024", "vector-256", "parsed"]


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    configuration: Configuration = PRODUCT_CONFIGURATION


class CitationOut(BaseModel):
    listing_id: str
    sentence: str


class AskResponse(BaseModel):
    answer: str
    no_match: bool
    citations: list[CitationOut]
    stale_mentions: list[str]
    unchecked_phrases: list[str]
    configuration: str
    cited_set_rule: str
    retrieved: list[str]
    fallback: bool
    notice: str = "Every listing is invented. No listing describes a real property."


class State:
    searcher: Searcher | None = None
    client: TeiClient | None = None
    conn: psycopg.Connection | None = None
    unmapped_path: Path | None = None
    lock = threading.Lock()


state = State()


def log_unmapped(question: str, configuration: str, phrases: Sequence[str], path: Path) -> None:
    """Append one JSON line describing the unchecked phrases of one answer to ``path``.

    The file is opened in append mode for each call, so lines from one process never interleave.
    An ``OSError`` is raised to the caller: a log that cannot be written is a failure.
    """
    record = {
        "time": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "question": question,
        "configuration": configuration,
        "unmapped": list(phrases),
        "notice": UNMAPPED_NOTICE,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def open_state() -> None:
    url = os.environ.get("DATABASE_URL")
    tei_url = os.environ.get("TEI_URL")
    if not url or not tei_url:
        raise RuntimeError("DATABASE_URL and TEI_URL must be set; see .env.example")
    state.conn = psycopg.connect(url, autocommit=True)
    state.client = TeiClient(tei_url)
    state.searcher = Searcher(state.conn, read_listings(), VectorCache(), state.client)
    state.unmapped_path = Path(os.environ.get("UNMAPPED_LOG") or UNMAPPED_LOG_DEFAULT)


def close_state() -> None:
    if state.client is not None:
        state.client.close()
    if state.conn is not None:
        state.conn.close()
    state.searcher = state.client = state.conn = None
    state.unmapped_path = None


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    open_state()
    try:
        yield
    finally:
        close_state()


app = FastAPI(
    title="Property enquiry assistant",
    description="Answers enquiries over invented UAE listings, citing listing IDs.",
    lifespan=lifespan,
)


def require_searcher() -> Searcher:
    if state.searcher is None:
        raise HTTPException(status_code=503, detail="the service is not initialised")
    return state.searcher


@app.get("/health")
def health() -> dict:
    searcher = require_searcher()
    with state.lock:
        try:
            total, embedded = searcher.conn.execute(
                "SELECT count(*), count(embedding) FROM listings"
            ).fetchone()
        except psycopg.Error as error:
            raise HTTPException(status_code=503, detail="database unavailable") from error
        tei_ok = searcher.client is not None and searcher.client.health()
    expected = len(searcher.listings)
    if total != expected or embedded != expected or not tei_ok:
        raise HTTPException(
            status_code=503,
            detail={
                "listings": total,
                "with_vectors": embedded,
                "expected": expected,
                "tei": tei_ok,
            },
        )
    return {"status": "ok", "listings": total, "with_vectors": embedded, "tei": tei_ok}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    searcher = require_searcher()
    with state.lock:
        try:
            retrieval, answer = searcher.ask(request.question, request.configuration)
        except (EmbeddingError, MissingVectorsError, psycopg.Error) as error:
            log.error("ask failed: %s", error)
            raise HTTPException(status_code=503, detail=str(error)) from error
    if answer.unchecked_phrases:
        if state.unmapped_path is not None:
            try:
                log_unmapped(
                    request.question,
                    answer.configuration,
                    answer.unchecked_phrases,
                    state.unmapped_path,
                )
            except OSError as error:
                log.error("could not write the unmapped-phrase log: %s", error)
                raise HTTPException(
                    status_code=500, detail="could not write the unmapped-phrase log"
                ) from error
        unmapped_log.info(
            json.dumps(
                {
                    "question": request.question,
                    "configuration": answer.configuration,
                    "unmapped": list(answer.unchecked_phrases),
                },
                ensure_ascii=False,
            )
        )
    return AskResponse(
        answer=answer.text,
        no_match=answer.no_match,
        citations=[
            CitationOut(listing_id=c.listing_id, sentence=c.sentence) for c in answer.citations
        ],
        stale_mentions=list(answer.stale_mentions),
        unchecked_phrases=list(answer.unchecked_phrases),
        configuration=answer.configuration,
        cited_set_rule=answer.cited_set_rule,
        retrieved=list(answer.retrieved),
        fallback=retrieval.fallback,
    )
