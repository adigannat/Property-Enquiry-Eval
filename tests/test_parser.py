"""Rule-parser tests. No database is needed.

Every expected value below is written out by hand from the rules in src/retrieval/parser.py and the
brief for task F3; none is computed by calling the parser.
"""

import json
import logging
from pathlib import Path

import pytest

from src.listings import MANIFEST_PATH, read_listings
from src.retrieval.parser import Filters, parse
from src.retrieval.vocab import AMENITIES, COMMUNITY_FORMS

REPO_ROOT = Path(__file__).resolve().parents[1]
RETRIEVAL_DIR = REPO_ROOT / "src" / "retrieval"
BUILDINGS = ("Maelford Lofts", "Ulvane Residences")

CASES = [
    # Negation (research D12): "no" and "without", "or" carry the exclusion across.
    pytest.param(
        "2-bed with gym but no balcony",
        (),
        Filters(bedrooms_any=(2,), amenities_required=("gym",), amenities_excluded=("balcony",)),
        id="negated-balcony-with-required-gym",
    ),
    pytest.param(
        "without a sea view",
        (),
        Filters(amenities_excluded=("sea view",)),
        id="without-a-sea-view",
    ),
    pytest.param(
        "no gym or shared pool",
        (),
        Filters(amenities_excluded=("gym", "shared pool")),
        id="or-carries-exclusion",
    ),
    pytest.param(
        "without any gym",
        (),
        Filters(amenities_excluded=("gym",)),
        id="without-any",
    ),
    pytest.param(
        "BALCONY and no SEA VIEW",
        (),
        Filters(amenities_required=("balcony",), amenities_excluded=("sea view",)),
        id="case-insensitive-amenities-with-negation",
    ),
    pytest.param(
        "Furnished 2 bed flat, Shared pool and no pets allowed",
        (),
        Filters(
            property_types=("apartment",),
            bedrooms_any=(2,),
            furnishing="furnished",
            amenities_required=("shared pool",),
            amenities_excluded=("pets allowed",),
        ),
        id="mixed-required-and-excluded",
    ),
    # Communities and transliteration.
    pytest.param(
        "Jumeira Village Circle",
        (),
        Filters(communities=("Jumeirah Village Circle",)),
        id="jumeira-village-circle",
    ),
    pytest.param("JVC", (), Filters(communities=("Jumeirah Village Circle",)), id="jvc"),
    pytest.param("the Marina", (), Filters(communities=("Dubai Marina",)), id="the-marina"),
    pytest.param("JLT", (), Filters(communities=("Jumeirah Lake Towers",)), id="jlt"),
    pytest.param(
        "Jumeira Lake Towers 2-bed rent",
        (),
        Filters(listing_type="rent", communities=("Jumeirah Lake Towers",), bedrooms_any=(2,)),
        id="transliterated-community-with-bedrooms-and-rent",
    ),
    pytest.param("reem", (), Filters(communities=("Al Reem Island",)), id="reem-short-form"),
    pytest.param("Al Raha", (), Filters(communities=("Al Raha Beach",)), id="al-raha-short-form"),
    pytest.param("Saadiyat", (), Filters(communities=("Saadiyat Island",)), id="saadiyat"),
    pytest.param(
        "Dubai Hills Estate", (), Filters(communities=("Dubai Hills Estate",)), id="dubai-hills"
    ),
    # Bedrooms.
    pytest.param("two bedroom", (), Filters(bedrooms_any=(2,)), id="two-bedroom-word"),
    pytest.param("3+ bedrooms", (), Filters(bedrooms_min=3), id="three-plus"),
    pytest.param("at least 4 beds", (), Filters(bedrooms_min=4), id="at-least-four-beds"),
    pytest.param("3 bedrooms or more", (), Filters(bedrooms_min=3), id="count-or-more"),
    pytest.param(
        "less than 3 bedrooms",
        (),
        Filters(bedrooms_max=2),
        id="less-than-three-bedrooms-is-max-two",
    ),
    pytest.param(
        "under 3 bedrooms",
        (),
        Filters(bedrooms_max=2),
        id="under-three-bedrooms-is-max-two",
    ),
    pytest.param(
        "less than 3 bedrooms in Mirdif",
        (),
        Filters(communities=("Mirdif",), bedrooms_max=2),
        id="less-than-three-bedrooms-in-mirdif-no-price-cap",
    ),
    pytest.param("up to 3 bedrooms", (), Filters(bedrooms_max=3), id="up-to-is-inclusive"),
    pytest.param("at most 3 bedrooms", (), Filters(bedrooms_max=3), id="at-most-is-inclusive"),
    pytest.param(
        "no more than 3 bedrooms",
        (),
        Filters(bedrooms_max=3),
        id="no-more-than-bedrooms-is-inclusive-no-price-cap",
    ),
    pytest.param("maximum 3 bedrooms", (), Filters(bedrooms_max=3), id="maximum-is-inclusive"),
    pytest.param("max 3 beds", (), Filters(bedrooms_max=3), id="max-beds-is-inclusive"),
    pytest.param(
        "up to 3 bedrooms with a balcony",
        (),
        Filters(bedrooms_max=3, amenities_required=("balcony",)),
        id="max-with-amenity-no-unmapped",
    ),
    pytest.param(
        "under AED 90,000 for a 2-bed",
        (),
        Filters(price_cap_aed=90_000, cap_field="either", bedrooms_any=(2,)),
        id="cap-and-two-bed-without-type",
    ),
    pytest.param("two or three bedrooms", (), Filters(bedrooms_any=(2, 3)), id="words-or"),
    pytest.param("2 or 3 bedrooms", (), Filters(bedrooms_any=(2, 3)), id="digits-or"),
    pytest.param(
        "with 2 or 3 bedrooms",
        (),
        Filters(bedrooms_any=(2, 3)),
        id="coordinated-count-after-with-not-unmapped",
    ),
    pytest.param("2-3 beds", (), Filters(bedrooms_any=(2, 3)), id="dash-range"),
    pytest.param("2–3 beds", (), Filters(bedrooms_any=(2, 3)), id="en-dash-range"),
    pytest.param("2 to 3 bedrooms", (), Filters(bedrooms_any=(2, 3)), id="to-range"),
    pytest.param(
        "1 to 3 bedrooms",
        (),
        Filters(bedrooms_any=(1, 2, 3)),
        id="to-range-includes-every-integer",
    ),
    pytest.param("2-bed", (), Filters(bedrooms_any=(2,)), id="hyphen-bed-is-not-a-range"),
    pytest.param(
        "a studio or a one-bed",
        (),
        Filters(property_types=("studio",), bedrooms_any=(1,)),
        id="studio-or-one-bed",
    ),
    pytest.param(
        "2 bhk per year up to 150k",
        (),
        Filters(
            listing_type="rent",
            bedrooms_any=(2,),
            price_cap_aed=150_000,
            cap_field="annual_rent_aed",
        ),
        id="bhk-and-per-year",
    ),
    # Price caps and listing type.
    pytest.param(
        "under AED 90,000 a year",
        (),
        Filters(listing_type="rent", price_cap_aed=90_000, cap_field="annual_rent_aed"),
        id="rent-cap-with-commas",
    ),
    pytest.param(
        "below 1.2m to buy",
        (),
        Filters(listing_type="sale", price_cap_aed=1_200_000, cap_field="price_aed"),
        id="sale-cap-decimal-million",
    ),
    pytest.param(
        "up to 2 million",
        (),
        Filters(price_cap_aed=2_000_000, cap_field="either"),
        id="either-cap-million",
    ),
    pytest.param("max 120k", (), Filters(price_cap_aed=120_000, cap_field="either"), id="max-120k"),
    pytest.param(
        "no more than 90k a year",
        (),
        Filters(listing_type="rent", price_cap_aed=90_000, cap_field="annual_rent_aed"),
        id="no-more-than-is-a-cap-not-a-negation",
    ),
    pytest.param(
        "rent or buy a villa",
        (),
        Filters(property_types=("villa",)),
        id="both-rent-and-sale-words-leave-type-unset",
    ),
    pytest.param(
        "Studio or apartment in JVC or the Marina, to rent",
        (),
        Filters(
            listing_type="rent",
            property_types=("apartment", "studio"),
            communities=("Dubai Marina", "Jumeirah Village Circle"),
        ),
        id="comparison-two-types-two-communities",
    ),
    # Furnishing.
    pytest.param("unfurnished", (), Filters(furnishing="unfurnished"), id="unfurnished"),
    pytest.param("not furnished", (), Filters(furnishing="unfurnished"), id="not-furnished"),
    pytest.param("part-furnished", (), Filters(furnishing="part-furnished"), id="part-furnished"),
    pytest.param("semi-furnished", (), Filters(furnishing="part-furnished"), id="semi-furnished"),
    pytest.param("furnished", (), Filters(furnishing="furnished"), id="furnished"),
    # Amenities are exact names, case-insensitive.
    pytest.param(
        "Shared BBQ area",
        (),
        Filters(amenities_required=("shared BBQ area",)),
        id="amenity-mixed-case",
    ),
    pytest.param(
        "SHARED bbq AREA",
        (),
        Filters(amenities_required=("shared BBQ area",)),
        id="amenity-upper-case",
    ),
    pytest.param(
        "maid’s room",
        (),
        Filters(amenities_required=("maid's room",)),
        id="typographic-apostrophe",
    ),
    pytest.param(
        "with balconies",
        (),
        Filters(unmapped=("balconies",)),
        id="plural-is-not-an-exact-amenity",
    ),
    # Availability, unmapped phrases and buildings.
    pytest.param(
        "still available?",
        (),
        Filters(wants_available=True),
        id="availability",
    ),
    pytest.param(
        "with a big kitchen",
        (),
        Filters(unmapped=("a big kitchen",)),
        id="unmapped-phrase",
    ),
    pytest.param(
        "We want something near the water with a good view, two bedrooms, not too expensive.",
        (),
        Filters(bedrooms_any=(2,), unmapped=("a good view",)),
        id="vague-question-with-unmapped-phrase",
    ),
    pytest.param(
        "Ulvane Residences 3 bed",
        BUILDINGS,
        Filters(buildings=("Ulvane Residences",), bedrooms_any=(3,)),
        id="building-name-passed-in",
    ),
]


@pytest.mark.parametrize(("question", "buildings", "expected"), CASES)
def test_parse_returns_expected_filters(
    question: str, buildings: tuple[str, ...], expected: Filters
) -> None:
    assert parse(question, buildings) == expected


def test_question_without_predicate_has_no_predicates() -> None:
    filters = parse("Is there anything good?")
    assert filters == Filters()
    assert not filters.has_predicates


def test_availability_alone_is_not_a_predicate() -> None:
    filters = parse("still available?")
    assert filters.wants_available
    assert not filters.has_predicates


def test_unmapped_phrase_is_logged_at_info(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO, logger="src.retrieval.parser"):
        parse("with a big kitchen")
    messages = [record.getMessage() for record in caplog.records]
    assert any("a big kitchen" in message for message in messages)


def test_amenity_names_come_from_the_manifest_vocabulary_key() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert len(AMENITIES) == 40
    assert AMENITIES == tuple(manifest["amenity_vocabulary"])


def test_community_forms_cover_the_sixteen_communities_in_the_data() -> None:
    data_communities = {row["community"] for row in read_listings()}
    assert len(data_communities) == 16
    assert set(COMMUNITY_FORMS) == data_communities
    for name, forms in COMMUNITY_FORMS.items():
        assert name.lower() in forms
        assert all(form == form.lower() for form in forms)


def test_description_aliases_appear_in_no_file_under_src_retrieval() -> None:
    marker = b"description_aliases"
    files = sorted(path for path in RETRIEVAL_DIR.rglob("*") if path.is_file())
    assert any(path.name == "parser.py" for path in files), "src/retrieval should hold parser.py"
    for path in files:
        assert marker not in path.read_bytes(), path.name
