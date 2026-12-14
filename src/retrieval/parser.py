"""Rule-based parser for property-enquiry questions (plan section 1; research D8 and D12).

A question is normalised, then matched on word boundaries against fixed rules, and the result is a
``Filters`` value of exact predicates. The parser uses no model and no randomness, so its output
repeats exactly. Building names are matched as predicates too. That goes beyond plan section 1's
list, because direct look-up questions name a building; the caller passes the names in.
"""

import logging
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from src.retrieval.vocab import AMENITIES, COMMUNITY_FORMS, TRANSLITERATIONS

LOGGER = logging.getLogger(__name__)

_APOSTROPHES = str.maketrans({"‘": "'", "’": "'", "ʼ": "'"})
_SPACES = re.compile(r"\s+")


def _wrap(pattern: str) -> str:
    """Require a non-word character, or the text edge, on both sides of the pattern."""
    return rf"(?<!\w)(?:{pattern})(?!\w)"


def _fold(text: str) -> str:
    """Lowercase, use straight apostrophes and collapse whitespace. No other rewriting."""
    return _SPACES.sub(" ", text.translate(_APOSTROPHES).lower()).strip()


def normalise(question: str) -> str:
    """Return the question in the form every rule matches against."""
    text = _fold(question)
    for pattern, replacement in TRANSLITERATIONS:
        text = re.sub(pattern, replacement, text)
    return text


@dataclass(frozen=True)
class Filters:
    """Exact predicates read from one question. Every tuple is sorted."""

    listing_type: str | None = None
    property_types: tuple[str, ...] = ()
    communities: tuple[str, ...] = ()
    buildings: tuple[str, ...] = ()
    bedrooms_any: tuple[int, ...] = ()
    bedrooms_min: int | None = None
    bedrooms_max: int | None = None
    price_cap_aed: int | None = None
    cap_field: str | None = None
    furnishing: str | None = None
    amenities_required: tuple[str, ...] = ()
    amenities_excluded: tuple[str, ...] = ()
    wants_available: bool = False
    unmapped: tuple[str, ...] = ()

    @property
    def has_predicates(self) -> bool:
        """True when any field other than wants_available and unmapped is set."""
        return (
            self.listing_type is not None
            or bool(self.property_types)
            or bool(self.communities)
            or bool(self.buildings)
            or bool(self.bedrooms_any)
            or self.bedrooms_min is not None
            or self.bedrooms_max is not None
            or self.price_cap_aed is not None
            or self.cap_field is not None
            or self.furnishing is not None
            or bool(self.amenities_required)
            or bool(self.amenities_excluded)
        )


# Listing type.
_RENT_RE = re.compile(
    _wrap(r"rent|rental|renting|lease|leasing|tenant|tenancy|per year|a year|yearly|annual rent")
)
_SALE_RE = re.compile(_wrap(r"buy|buying|purchase|for sale|to own"))

# Property types.
_PROPERTY_RES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("apartment", re.compile(_wrap(r"apartments?|flats?"))),
    ("studio", re.compile(_wrap(r"studios?"))),
    ("townhouse", re.compile(_wrap(r"town ?houses?"))),
    ("villa", re.compile(_wrap(r"villas?"))),
)

# Bedrooms. A count is a digit 1 to 9 or a word one to nine.
_WORD_NUMBERS: dict[str, int] = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
}
_NUM_TOKEN = r"[1-9]|one|two|three|four|five|six|seven|eight|nine"
_NUMBER = rf"(?P<n>{_NUM_TOKEN})"
_BED = r"(?:bedrooms|bedroom|beds|bed|bhk|br)"
_MIN_BED_RES: tuple[re.Pattern[str], ...] = (
    re.compile(_wrap(rf"at least\s+{_NUMBER}[- ]?{_BED}")),
    re.compile(_wrap(rf"{_NUMBER}\+[- ]?{_BED}")),
    re.compile(_wrap(rf"{_NUMBER}[- ]?{_BED}\s+or\s+more")),
    re.compile(_wrap(rf"{_NUMBER}\s+or\s+more\s+{_BED}")),
)
# "less than N" and "under N" give a maximum of N - 1 (strict); the others give N.
_STRICT_MAX_BED_RE = re.compile(_wrap(rf"(?:less than|under)\s+{_NUMBER}[- ]?{_BED}"))
_INCLUSIVE_MAX_BED_RE = re.compile(
    _wrap(rf"(?:up to|at most|no more than|max(?:imum)?)\s+{_NUMBER}[- ]?{_BED}")
)
# Two counts joined by "or", "to" or a dash. "to" and a dash include every integer between them.
_RANGE_BED_RE = re.compile(
    _wrap(
        rf"(?P<a>{_NUM_TOKEN})(?P<sep>\s+or\s+|\s+to\s+|\s*[-–]\s*)(?P<b>{_NUM_TOKEN})[- ]?{_BED}"
    )
)
_EXACT_BED_RE = re.compile(_wrap(rf"{_NUMBER}[- ]?{_BED}"))

# Price cap. The number must not be a bedroom count or a "3+" form.
_PRICE_KEYWORDS = r"under|below|less than|up to|max(?:imum)?|within|no more than|budget of"
_PRICE_NUMBER = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
_PRICE_RE = re.compile(
    rf"(?<!\w)(?:{_PRICE_KEYWORDS})\s+(?:aed\s*)?(?P<num>{_PRICE_NUMBER})(?!\d)"
    rf"(?!\s*\+)(?![- ]?{_BED}(?!\w))"
    r"(?:\s*(?P<mult>thousand|million|mn|k|m)(?!\w))?"
)
_MULTIPLIERS: dict[str, int] = {
    "thousand": 1_000,
    "k": 1_000,
    "million": 1_000_000,
    "mn": 1_000_000,
    "m": 1_000_000,
}
_CAP_FIELDS: dict[str | None, str] = {"rent": "annual_rent_aed", "sale": "price_aed"}

# Furnishing. The longer forms are checked first.
_UNFURNISHED_RE = re.compile(_wrap(r"unfurnished|not furnished"))
_PART_FURNISHED_RE = re.compile(_wrap(r"part[- ]furnished|partly furnished|semi[- ]furnished"))
_FURNISHED_RE = re.compile(_wrap(r"furnished"))

_AVAILABLE_RE = re.compile(_wrap(r"available|availability|on the market|vacant"))

# Negation (research D12): "no X" or "without X", optionally with a, an or any.
_NEGATION_RE = re.compile(r"(?<!\w)(?:no|without)\s+(?:(?:a|an|any)\s+)?$")
_OR_GAP_RE = re.compile(r"\s+or\s+")

# Phrases after a trigger word, up to the next delimiter. They are logged when unmapped.
_PHRASE_END = r"(?=[,.;?!]|\s+(?:and|or|in|on|at|near|under)\s+|$)"
_TRIGGER_RE = re.compile(
    r"(?<!\w)(?:with|has|have|having|including|plus|no|without)(?!\w)\s*"
    r"(?P<phrase>[^,.;?!]+?)" + _PHRASE_END
)
# A phrase joined to the one before by "and" or "or" ("with a gym and a home cinema").
_JOINED_RE = re.compile(r"\s+(?:and|or)\s+(?P<phrase>[^,.;?!]+?)" + _PHRASE_END)


def _blank_spans(text: str, spans: Iterable[tuple[int, int]]) -> str:
    """Replace each span with spaces of the same length, so later offsets do not move."""
    chars = list(text)
    for start, end in spans:
        for index in range(start, end):
            chars[index] = " "
    return "".join(chars)


def _scan(text: str, forms: Sequence[tuple[str, str]]) -> tuple[list[tuple[int, int, str]], str]:
    """Find each (form, canonical) pair as a whole phrase, longest form first.

    Matched spans are blanked before the next form is tried, so a short form cannot match inside a
    longer one. Returns the spans with their canonical names and the blanked text.
    """
    spans: list[tuple[int, int, str]] = []
    ordered = sorted(forms, key=lambda item: (-len(item[0]), item[0], item[1]))
    for form, canonical in ordered:
        found = [match.span() for match in re.finditer(_wrap(re.escape(form)), text)]
        spans.extend((start, end, canonical) for start, end in found)
        text = _blank_spans(text, found)
    return spans, text


def _listing_type(norm: str) -> str | None:
    rent = _RENT_RE.search(norm) is not None
    sale = _SALE_RE.search(norm) is not None
    if rent == sale:
        return None
    return "rent" if rent else "sale"


def _count(token: str) -> int:
    return int(token) if token.isdigit() else _WORD_NUMBERS[token]


def _bedrooms(
    norm: str,
) -> tuple[tuple[int, ...], int | None, int | None, list[tuple[int, int]]]:
    """Return (exact counts, minimum, maximum, spans of every bedroom phrase).

    Each form is masked once it is read, so a count is never read twice: maximums first, then
    minimums, coordinated counts, and finally single counts.
    """
    text = norm
    spans: list[tuple[int, int]] = []
    maximums: list[int] = []
    for pattern, offset in ((_STRICT_MAX_BED_RE, -1), (_INCLUSIVE_MAX_BED_RE, 0)):
        matches = list(pattern.finditer(text))
        maximums.extend(_count(match.group("n")) + offset for match in matches)
        spans.extend(match.span() for match in matches)
        text = _blank_spans(text, [match.span() for match in matches])
    minimums: list[int] = []
    for pattern in _MIN_BED_RES:
        matches = list(pattern.finditer(text))
        minimums.extend(_count(match.group("n")) for match in matches)
        spans.extend(match.span() for match in matches)
        text = _blank_spans(text, [match.span() for match in matches])
    exact: set[int] = set()
    ranges = list(_RANGE_BED_RE.finditer(text))
    for match in ranges:
        low, high = _count(match.group("a")), _count(match.group("b"))
        if match.group("sep").strip() == "or":
            exact.update((low, high))
        else:
            exact.update(range(min(low, high), max(low, high) + 1))
    spans.extend(match.span() for match in ranges)
    text = _blank_spans(text, [match.span() for match in ranges])
    for match in _EXACT_BED_RE.finditer(text):
        exact.add(_count(match.group("n")))
        spans.append(match.span())
    return (
        tuple(sorted(exact)),
        (min(minimums) if minimums else None),
        (min(maximums) if maximums else None),
        spans,
    )


def _price_cap(norm: str, listing_type: str | None) -> tuple[int | None, str | None]:
    values: list[int] = []
    for match in _PRICE_RE.finditer(norm):
        amount = Decimal(match.group("num").replace(",", ""))
        amount *= _MULTIPLIERS.get(match.group("mult") or "", 1)
        values.append(int(amount.to_integral_value(rounding=ROUND_HALF_UP)))
    if not values:
        return None, None
    return min(values), _CAP_FIELDS.get(listing_type, "either")


def _furnishing(norm: str) -> str | None:
    if _UNFURNISHED_RE.search(norm):
        return "unfurnished"
    if _PART_FURNISHED_RE.search(norm):
        return "part-furnished"
    if _FURNISHED_RE.search(norm):
        return "furnished"
    return None


def _split_amenities(
    norm: str, spans: Sequence[tuple[int, int, str]]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return (required, excluded) amenities.

    An amenity is excluded when directly preceded by "no" or "without" (optionally with a, an or
    any). The exclusion carries across "or" to an amenity that directly follows.
    """
    required: list[str] = []
    excluded: list[str] = []
    previous_end = -1
    previous_excluded = False
    for start, end, name in sorted(spans):
        negated = _NEGATION_RE.search(norm[:start]) is not None
        if (
            not negated
            and previous_excluded
            and _OR_GAP_RE.fullmatch(norm[previous_end:start]) is not None
        ):
            negated = True
        (excluded if negated else required).append(name)
        previous_end = end
        previous_excluded = negated
    return tuple(sorted(set(required))), tuple(sorted(set(excluded)))


_KNOWN_RES: tuple[re.Pattern[str], ...] = (
    *(re.compile(_wrap(re.escape(name.lower()))) for name in AMENITIES),
    *(re.compile(_wrap(re.escape(form))) for forms in COMMUNITY_FORMS.values() for form in forms),
    *(pattern for _, pattern in _PROPERTY_RES),
    _UNFURNISHED_RE,
    _PART_FURNISHED_RE,
    _FURNISHED_RE,
    _EXACT_BED_RE,
    *_MIN_BED_RES,
    _STRICT_MAX_BED_RE,
    _INCLUSIVE_MAX_BED_RE,
    _RANGE_BED_RE,
    _AVAILABLE_RE,
)


def _is_known(phrase: str, buildings: Sequence[str]) -> bool:
    if any(pattern.search(phrase) for pattern in _KNOWN_RES):
        return True
    return any(
        re.search(_wrap(re.escape(_fold(name))), phrase) for name in buildings if _fold(name)
    )


def _unmapped(norm: str, buildings: Sequence[str]) -> tuple[str, ...]:
    """Collect phrases after a trigger word that contain no known match, and log each one."""
    found: set[str] = set()
    for match in _TRIGGER_RE.finditer(norm):
        # "no more than" is a price keyword, not a negation.
        if norm.startswith("no more than", match.start()):
            continue
        phrases = [match.group("phrase")]
        joined = _JOINED_RE.match(norm, match.end())
        while joined:
            phrases.append(joined.group("phrase"))
            joined = _JOINED_RE.match(norm, joined.end())
        for phrase in (p.strip() for p in phrases):
            if phrase and not _is_known(phrase, buildings):
                found.add(phrase)
    for phrase in sorted(found):
        LOGGER.info("unmapped phrase, not used for retrieval: %r", phrase)
    return tuple(sorted(found))


def parse(question: str, buildings: Sequence[str] = ()) -> Filters:
    """Parse one question into exact predicates. ``buildings`` are the database's building names."""
    norm = normalise(question)
    listing_type = _listing_type(norm)
    property_types = tuple(
        sorted({name for name, pattern in _PROPERTY_RES if pattern.search(norm)})
    )
    bedrooms_any, bedrooms_min, bedrooms_max, bedroom_spans = _bedrooms(norm)
    price_cap_aed, cap_field = _price_cap(norm, listing_type)
    building_forms = sorted({(_fold(name), name) for name in buildings if _fold(name)})
    building_spans, work = _scan(norm, building_forms)
    community_forms = [(form, name) for name, forms in COMMUNITY_FORMS.items() for form in forms]
    community_spans, work = _scan(work, community_forms)
    amenity_spans, _ = _scan(work, [(name.lower(), name) for name in AMENITIES])
    required, excluded = _split_amenities(norm, amenity_spans)
    return Filters(
        listing_type=listing_type,
        property_types=property_types,
        communities=tuple(sorted({name for _, _, name in community_spans})),
        buildings=tuple(sorted({name for _, _, name in building_spans})),
        bedrooms_any=bedrooms_any,
        bedrooms_min=bedrooms_min,
        bedrooms_max=bedrooms_max,
        price_cap_aed=price_cap_aed,
        cap_field=cap_field,
        furnishing=_furnishing(norm),
        amenities_required=required,
        amenities_excluded=excluded,
        wants_available=_AVAILABLE_RE.search(norm) is not None,
        # Bedroom phrases are blanked first, so "with 2 or 3 bedrooms" does not log "2".
        unmapped=_unmapped(_blank_spans(norm, bedroom_spans), buildings),
    )
