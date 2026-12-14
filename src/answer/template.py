"""Template answers: one sentence per cited listing, written only from stored fields.

The cited-set rule is declared here before any scored run (research D26). ``verified`` cites the
retrieved listings that pass the no-match decision, at most ``CITE_CAP``; ``top_k_available``
cites the retrieved top k minus sold and let listings. Under both rules the answer is "no match"
when the no-match decision finds no verified listing.

Every value a sentence states is also recorded in its citation's ``stated`` fields, which the
supported-answer check compares with the stored listing (plan section 4).
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from src.answer.no_match import stale_matches, verified_ids
from src.retrieval.parser import Filters

CITED_SET_RULES = ("verified", "top_k_available")
CITED_SET_RULE = "verified"
CITE_CAP = 5

STATED_FIELDS = (
    "listing_type",
    "property_type",
    "bedrooms",
    "building",
    "community",
    "price_aed",
    "annual_rent_aed",
    "furnishing",
    "size_sqft",
    "status",
)


@dataclass(frozen=True)
class Citation:
    listing_id: str
    sentence: str
    stated: tuple[tuple[str, Any], ...]


@dataclass(frozen=True)
class Answer:
    question: str
    configuration: str
    cited_set_rule: str
    retrieved: tuple[str, ...]
    no_match: bool
    citations: tuple[Citation, ...]
    stale_mentions: tuple[str, ...]
    unchecked_phrases: tuple[str, ...]
    predicates_parsed: bool
    text: str

    @property
    def cited_ids(self) -> tuple[str, ...]:
        return tuple(citation.listing_id for citation in self.citations)


def stated_values(row: Mapping[str, Any]) -> tuple[tuple[str, Any], ...]:
    """The fields a listing sentence states, with the listing's stored values."""
    values = []
    for field in STATED_FIELDS:
        value = row[field]
        if value is None:
            continue
        values.append((field, value))
    return tuple(values)


def describe(row: Mapping[str, Any]) -> str:
    """The noun phrase for a listing, for example "3-bedroom townhouse"."""
    if row["property_type"] == "studio":
        return "studio"
    return f"{row['bedrooms']}-bedroom {row['property_type']}"


def price_phrase(row: Mapping[str, Any]) -> str:
    if row["listing_type"] == "sale":
        return f"for sale at AED {row['price_aed']:,}"
    return f"for rent at AED {row['annual_rent_aed']:,} a year"


def listing_sentence(row: Mapping[str, Any]) -> str:
    """One sentence stating the listing's fields, from stored values only."""
    return (
        f"{row['listing_id']}: {describe(row)} in {row['building']}, {row['community']}, "
        f"{price_phrase(row)}, {row['furnishing']}, {row['size_sqft']:,} sq ft, {row['status']}."
    )


def stale_sentence(row: Mapping[str, Any]) -> str:
    verb = "has been sold" if row["status"] == "sold" else "has been let"
    return f"{row['listing_id']}, the {describe(row)} in {row['building']}, {verb}."


def cite(row: Mapping[str, Any]) -> Citation:
    return Citation(row["listing_id"], listing_sentence(row), stated_values(row))


def compose(
    question: str,
    configuration: str,
    ranked_ids: Sequence[str],
    filters: Filters,
    listings: Mapping[str, Mapping[str, Any]],
    rule: str = CITED_SET_RULE,
) -> Answer:
    """Compose the answer for one question from a configuration's retrieved top k."""
    if rule not in CITED_SET_RULES:
        raise ValueError(f"unknown cited-set rule {rule!r}")
    for listing_id in ranked_ids:
        if listing_id not in listings:
            raise KeyError(f"retrieved listing {listing_id} is not in the dataset")
    verified = verified_ids(ranked_ids, filters, listings)
    no_match = not verified
    if no_match:
        cited: list[str] = []
    elif rule == "verified":
        cited = verified[:CITE_CAP]
    else:
        cited = [i for i in ranked_ids if not listings[i]["stale"]][:CITE_CAP]
    stale = stale_matches(ranked_ids, filters, listings) if no_match else []
    citations = tuple(cite(listings[listing_id]) for listing_id in cited)

    lines: list[str] = []
    if no_match:
        lines.append("No available listing matches this enquiry.")
        lines.extend(stale_sentence(listings[listing_id]) for listing_id in stale)
    else:
        if not filters.has_predicates:
            lines.append(
                "I could not read a specific requirement, so these are the closest available "
                "listings."
            )
        elif rule == "verified" and filters.unmapped:
            # A phrase was not checked, so the header must not claim the listings match the enquiry.
            count = len(citations)
            if count == 1:
                lines.append("1 available listing meets every requirement I could check:")
            else:
                lines.append(f"{count} available listings meet every requirement I could check:")
        elif rule == "verified":
            count = len(citations)
            noun = "listing matches" if count == 1 else "listings match"
            lines.append(f"{count} available {noun}:")
        else:
            meeting = sum(1 for listing_id in cited if listing_id in verified)
            lines.append(
                f"The closest available listings; {meeting} of {len(cited)} meet every "
                "requirement I could read:"
            )
        lines.extend(citation.sentence for citation in citations)
    if filters.unmapped:
        quoted = ", ".join(f'"{phrase}"' for phrase in filters.unmapped)
        lines.append(f"I could not check: {quoted}.")

    return Answer(
        question=question,
        configuration=configuration,
        cited_set_rule=rule,
        retrieved=tuple(ranked_ids),
        no_match=no_match,
        citations=citations,
        stale_mentions=tuple(stale),
        unchecked_phrases=tuple(filters.unmapped),
        predicates_parsed=filters.has_predicates,
        text="\n".join(lines),
    )
