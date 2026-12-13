"""Okapi BM25 keyword retriever over the listing text (research D3, docs/RESEARCH-2026-12.md).

For a query with tokens q1 ... qn (repeats counted) and a document d:

    score(q, d) = sum over i of idf(qi) * tf * (K1 + 1) / (tf + K1 * (1 - B + B * dl / avgdl))

    idf(t) = ln(1 + (N - n + 0.5) / (n + 0.5))

where tf is the term's count in d, dl is the length of d in tokens, avgdl is the mean document
length, N is the number of documents and n is the number of documents containing t. Terms absent
from d add 0. K1 = 1.2 and B = 0.75 are fixed before any run and are never tuned on the owner's
questions (research D3).
"""

import argparse
import math
import re
from collections import Counter
from collections.abc import Callable, Sequence
from typing import Any

from src.documents import listing_text
from src.listings import read_listings

K1 = 1.2
B = 0.75

_PLURAL_KEEP: frozenset[str] = frozenset({"does", "mews", "minus", "plus", "status", "tennis"})


def tokenize(text: str) -> list[str]:
    """Return the lower-cased runs of ASCII letters and digits. No stemming, no stop words."""
    return re.findall(r"[a-z0-9]+", text.lower())


def fold_plural_token(token: str) -> str:
    """Fold regular English plural suffixes on a single token (research D22)."""
    if len(token) <= 3 or token in _PLURAL_KEEP or token.endswith(("ss", "us", "is")):
        return token
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 4 and token.endswith(("ches", "shes", "sses", "xes", "zes")):
        return token[:-2]
    if token.endswith("s"):
        return token[:-1]
    return token


def tokenize_plural_folded(text: str) -> list[str]:
    """Tokenize with regex ``[a-z0-9]+`` and apply pre-frozen plural-only folding (research D22)."""
    return [fold_plural_token(token) for token in tokenize(text)]


class BM25:
    """A BM25 index over (doc_id, text) pairs, with scores computed from precomputed counts."""

    def __init__(
        self,
        docs: Sequence[tuple[str, str]],
        k1: float = K1,
        b: float = B,
        tokenizer: Callable[[str], list[str]] = tokenize,
    ) -> None:
        """Index the documents.

        Raise ValueError for an empty corpus, duplicate ids, k1 < 0 or b outside 0 to 1.
        """
        if not docs:
            raise ValueError("the corpus is empty")
        if not k1 >= 0:
            raise ValueError(f"k1 must be zero or more, got {k1}")
        if not 0 <= b <= 1:
            raise ValueError(f"b must be between 0 and 1, got {b}")
        id_counts = Counter(doc_id for doc_id, _ in docs)
        duplicates = sorted(doc_id for doc_id, count in id_counts.items() if count > 1)
        if duplicates:
            raise ValueError(f"duplicate document ids: {duplicates}")
        self._k1 = k1
        self._b = b
        self._tokenizer = tokenizer
        self._n = len(docs)
        self._term_counts: dict[str, Counter[str]] = {}
        self._lengths: dict[str, int] = {}
        document_frequency: Counter[str] = Counter()
        for doc_id, text in docs:
            tokens = self._tokenizer(text)
            counts = Counter(tokens)
            self._term_counts[doc_id] = counts
            self._lengths[doc_id] = len(tokens)
            document_frequency.update(counts.keys())
        self._document_frequency = dict(document_frequency)
        self._avgdl = sum(self._lengths.values()) / self._n

    def idf(self, term: str) -> float:
        """Return ln(1 + (N - n + 0.5) / (n + 0.5)), with n the documents holding the term."""
        n = self._document_frequency.get(term, 0)
        return math.log(1 + (self._n - n + 0.5) / (n + 0.5))

    def score(self, query: str, doc_id: str) -> float:
        """Return the BM25 score of the query against one document.

        Raise KeyError for an unknown id.
        """
        counts = self._term_counts[doc_id]
        length = self._lengths[doc_id]
        total = 0.0
        for term in self._tokenizer(query):
            tf = counts.get(term, 0)
            if tf == 0:
                continue
            norm = 1 - self._b + self._b * length / self._avgdl
            total += self.idf(term) * tf * (self._k1 + 1) / (tf + self._k1 * norm)
        return total

    def search(self, query: str, k: int) -> list[tuple[str, float]]:
        """Return up to k (doc_id, score) hits with score > 0, scores rounded to six places.

        Hits sort by score descending, then doc_id ascending. Raise ValueError when k < 1. A query
        with no tokens returns an empty list.
        """
        if k < 1:
            raise ValueError(f"k must be at least 1, got {k}")
        if not self._tokenizer(query):
            return []
        hits: list[tuple[str, float]] = []
        for doc_id in self._term_counts:
            raw = self.score(query, doc_id)
            if raw > 0:
                hits.append((doc_id, round(raw, 6)))
        hits.sort(key=lambda hit: (-hit[1], hit[0]))
        return hits[:k]


def from_listings(
    rows: Sequence[dict[str, Any]],
    tokenizer: Callable[[str], list[str]] = tokenize,
) -> BM25:
    """Index listing rows, one document per listing: (listing_id, listing_text(row))."""
    return BM25([(row["listing_id"], listing_text(row)) for row in rows], tokenizer=tokenizer)


def main(argv: Sequence[str] | None = None) -> int:
    """Print the top hits for a query over the committed listings, one line per hit.

    Each line is `rank<TAB>listing_id<TAB>score`.
    """
    parser = argparse.ArgumentParser(description="Rank the invented listings with BM25.")
    parser.add_argument("query")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args(argv)
    if args.k < 1:
        parser.error("-k must be at least 1")
    index = from_listings(read_listings())
    for rank, (doc_id, score) in enumerate(index.search(args.query, args.k), start=1):
        print(f"{rank}\t{doc_id}\t{score:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
