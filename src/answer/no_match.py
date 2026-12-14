"""The no-match decision: verify retrieved listings against the question's parsed predicates.

A retrieved listing is *verified* when it is available (not sold or let) and satisfies every
predicate the rule parser read from the question. The answer is "no match" when no listing in the
retrieved top k is verified. With no parsed predicate there is nothing to verify against, so every
available retrieved listing counts as verified, and the answer says so.

The rule has no score threshold and no fitted constant, so nothing is tuned on scored questions
(research D7). It is the same for every configuration: BM25, both vector sizes and parsed filters
differ only in which listings they put in the top k.
"""

from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from src.retrieval.parsed import matches
from src.retrieval.parser import Filters


def is_verified(row: Mapping[str, Any], filters: Filters) -> bool:
    """True when the listing is available and meets every parsed predicate."""
    if row["stale"]:
        return False
    return not filters.has_predicates or matches(filters, dict(row))


def verified_ids(
    ranked_ids: Sequence[str], filters: Filters, listings: Mapping[str, Mapping[str, Any]]
) -> list[str]:
    """The retrieved IDs that are verified, in retrieved order."""
    return [listing_id for listing_id in ranked_ids if is_verified(listings[listing_id], filters)]


def is_no_match(
    ranked_ids: Sequence[str], filters: Filters, listings: Mapping[str, Mapping[str, Any]]
) -> bool:
    """True when no retrieved listing is verified."""
    return not verified_ids(ranked_ids, filters, listings)


def stale_matches(
    ranked_ids: Sequence[str], filters: Filters, listings: Mapping[str, Mapping[str, Any]]
) -> list[str]:
    """Retrieved listings that meet the parsed predicates but are sold or let.

    A no-match answer names them, so a question about a let flat says it was let. With no parsed
    predicate, nothing is named.
    """
    if not filters.has_predicates:
        return []
    ignoring_availability = replace(filters, wants_available=False)
    return [
        listing_id
        for listing_id in ranked_ids
        if listings[listing_id]["stale"]
        and matches(ignoring_availability, dict(listings[listing_id]))
    ]
