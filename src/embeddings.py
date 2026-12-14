"""Vectors from Qwen3-Embedding-0.6B served by TEI, and the committed vector cache.

The model, revision and image are pinned (research D21, D28). The client sends one text per request,
and TEI runs with ``MAX_BATCH_REQUESTS=1``, so padding never depends on how inputs were batched
(D21). Queries take the model card's instruction format with one fixed task sentence; documents take
no instruction (D6(b)). The 256-dimension vector is the first 256 values of the 1,024-dimension
vector, compared by cosine distance (D6(a)).

Every vector is stored in ``eval/cache/vectors.jsonl`` under the SHA-256 of the exact text that was
embedded (D5). A scored run reads vectors from that file, so repeating a run does not depend on TEI
producing the same floats twice. A missing vector with no TEI client is an error, never a fallback.
"""

import base64
import hashlib
import json
import math
import struct
from collections.abc import Sequence
from pathlib import Path

import httpx

MODEL_ID = "Qwen/Qwen3-Embedding-0.6B"
MODEL_REVISION = "97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3"
TEI_IMAGE = (
    "ghcr.io/huggingface/text-embeddings-inference:cpu-1.10.1"
    "@sha256:65757d88b73e0a897d63716e4069116e90789b3dd7524dab420133f175e3718f"
)
FULL_DIM = 1024
SHORT_DIM = 256
# The one task sentence for queries, fixed before any scored run (D6(b)).
QUERY_TASK = "Given a property enquiry from a buyer or tenant, retrieve the listings that match it"
NORM_TOLERANCE = 1e-4

REPO_ROOT = Path(__file__).resolve().parents[1]
CACHE_PATH = REPO_ROOT / "eval" / "cache" / "vectors.jsonl"
CACHE_NOTICE = (
    "Vectors of invented listing text and of queries, from the pinned model. "
    "Keys are SHA-256 hashes of the exact UTF-8 text embedded."
)

Vector = tuple[float, ...]


class EmbeddingError(RuntimeError):
    """TEI failed, returned a malformed vector, or a needed vector is not cached."""


def query_input(question: str, task: str = QUERY_TASK) -> str:
    """Return the model card's query format: ``Instruct: {task}\\nQuery:{question}``."""
    return f"Instruct: {task}\nQuery:{question}"


def text_key(text: str) -> str:
    """Return the cache key for a text: the SHA-256 of its UTF-8 bytes."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def as_float32(values: Sequence[float]) -> Vector:
    """Round every value to float32, the precision TEI computes and the cache stores."""
    return struct.unpack(f"<{len(values)}f", struct.pack(f"<{len(values)}f", *values))


def check_vector(vector: Sequence[float], dim: int = FULL_DIM) -> None:
    """Raise EmbeddingError unless the vector has ``dim`` finite values and unit norm."""
    if len(vector) != dim:
        raise EmbeddingError(f"expected {dim} values, got {len(vector)}")
    if not all(math.isfinite(value) for value in vector):
        raise EmbeddingError("vector has a non-finite value")
    norm = math.sqrt(math.fsum(value * value for value in vector))
    if abs(norm - 1.0) > NORM_TOLERANCE:
        raise EmbeddingError(f"vector norm {norm:.6f} is not 1 within {NORM_TOLERANCE}")


def shorten(vector: Sequence[float], dim: int = SHORT_DIM) -> Vector:
    """Return the first ``dim`` values. Cosine distance needs no renormalising (D6(a))."""
    if dim > len(vector):
        raise ValueError(f"cannot shorten a {len(vector)}-value vector to {dim}")
    return tuple(vector[:dim])


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    """Return the cosine similarity of two equal-length vectors."""
    if len(a) != len(b):
        raise ValueError("vectors differ in length")
    dot = math.fsum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(math.fsum(x * x for x in a))
    norm_b = math.sqrt(math.fsum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        raise ValueError("cosine of a zero vector")
    return dot / (norm_a * norm_b)


def pgvector_literal(vector: Sequence[float]) -> str:
    """Return the text form pgvector parses, ``[v1,v2,...]``, with exact float reprs."""
    return "[" + ",".join(repr(float(value)) for value in vector) + "]"


class TeiClient:
    """A client for TEI's ``/embed`` route that sends exactly one text per request."""

    def __init__(
        self,
        base_url: str,
        timeout: float = 120.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self._http = httpx.Client(timeout=timeout, transport=transport)

    def close(self) -> None:
        self._http.close()

    def health(self) -> bool:
        """Return True when ``GET /health`` answers 200."""
        try:
            return self._http.get(f"{self.base_url}/health").status_code == 200
        except httpx.HTTPError:
            return False

    def info(self) -> dict:
        """Return TEI's ``GET /info`` body: the model ID, revision and settings it is serving."""
        response = self._http.get(f"{self.base_url}/info")
        response.raise_for_status()
        return response.json()

    def embed(self, text: str) -> Vector:
        """Embed one text, normalised by TEI, and check the result before returning it."""
        try:
            response = self._http.post(
                f"{self.base_url}/embed",
                json={"inputs": text, "normalize": True, "truncate": False},
            )
        except httpx.HTTPError as error:
            raise EmbeddingError(f"TEI request failed: {error}") from error
        if response.status_code != 200:
            raise EmbeddingError(f"TEI returned {response.status_code}: {response.text[:200]}")
        body = response.json()
        if not isinstance(body, list) or len(body) != 1:
            raise EmbeddingError("TEI did not return exactly one vector")
        vector = as_float32(body[0])
        check_vector(vector)
        return vector


class VectorCache:
    """Vectors keyed by the SHA-256 of the embedded text, stored as base64 little-endian float32.

    Line 1 of the file is a header naming the model and revision. Each later line is one
    ``{"sha256": ..., "vector": ...}`` object, sorted by key, so the same vectors always give the
    same bytes.
    """

    def __init__(
        self,
        path: Path = CACHE_PATH,
        *,
        notice: str = CACHE_NOTICE,
        invented: bool = True,
    ) -> None:
        """Open or start a cache. ``notice`` and ``invented`` are written into the header on save.

        An existing file must have the same ``invented`` value, so vectors of invented listings and
        vectors of third-party text cannot be mixed up by a path mistake.
        """
        self.path = path
        self.notice = notice
        self.invented = invented
        self._vectors: dict[str, Vector] = {}
        self.dirty = False
        if path.exists():
            self._read()

    def _read(self) -> None:
        lines = self.path.read_text(encoding="utf-8").splitlines()
        header = json.loads(lines[0])
        if header.get("model_id") != MODEL_ID or header.get("revision") != MODEL_REVISION:
            raise EmbeddingError(f"{self.path} was built with another model or revision")
        if header.get("invented") != self.invented:
            raise EmbeddingError(
                f"{self.path} has invented={header.get('invented')!r} in its header, but this "
                f"cache was opened with invented={self.invented!r}; it holds other vectors"
            )
        for line in lines[1:]:
            entry = json.loads(line)
            raw = base64.b64decode(entry["vector"])
            vector = struct.unpack(f"<{len(raw) // 4}f", raw)
            check_vector(vector)
            self._vectors[entry["sha256"]] = vector

    def __len__(self) -> int:
        return len(self._vectors)

    def __contains__(self, text: str) -> bool:
        return text_key(text) in self._vectors

    def get(self, text: str) -> Vector:
        """Return the cached vector for this exact text, or raise EmbeddingError."""
        try:
            return self._vectors[text_key(text)]
        except KeyError:
            raise EmbeddingError(f"no cached vector for text starting {text[:60]!r}") from None

    def put(self, text: str, vector: Sequence[float]) -> None:
        stored = as_float32(vector)
        check_vector(stored)
        key = text_key(text)
        if self._vectors.get(key) != stored:
            self._vectors[key] = stored
            self.dirty = True

    def embed(self, text: str, client: TeiClient | None) -> Vector:
        """Return the cached vector, or embed with TEI and cache it. No client means cache only."""
        key = text_key(text)
        if key in self._vectors:
            return self._vectors[key]
        if client is None:
            raise EmbeddingError(
                f"no cached vector for text starting {text[:60]!r} and no TEI client"
            )
        vector = client.embed(text)
        self.put(text, vector)
        return vector

    def save(self) -> None:
        """Write the cache sorted by key, with a trailing newline."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        header = {
            "notice": self.notice,
            "invented": self.invented,
            "model_id": MODEL_ID,
            "revision": MODEL_REVISION,
            "dim": FULL_DIM,
            "dtype": "float32-le",
        }
        lines = [json.dumps(header, sort_keys=True)]
        for key in sorted(self._vectors):
            packed = struct.pack(f"<{FULL_DIM}f", *self._vectors[key])
            lines.append(
                json.dumps(
                    {"sha256": key, "vector": base64.b64encode(packed).decode("ascii")},
                    sort_keys=True,
                )
            )
        self.path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        self.dirty = False
