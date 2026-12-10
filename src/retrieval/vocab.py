"""Parser-owned vocabulary: canonical amenity names, community forms and spelling rules.

The amenity names are read from the ``amenity_vocabulary`` key of the listing manifest and from
no other key, so the generator's description phrasings never reach the parser (plan section 1).
The community forms and the transliteration rule are written here by hand.
"""

import json

from src.listings import MANIFEST_PATH


def _read_amenity_names() -> tuple[str, ...]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return tuple(manifest["amenity_vocabulary"])


AMENITIES: tuple[str, ...] = _read_amenity_names()

COMMUNITY_FORMS: dict[str, tuple[str, ...]] = {
    "Al Furjan": ("al furjan", "furjan"),
    "Al Raha Beach": ("al raha beach", "al raha", "raha beach"),
    "Al Reem Island": ("al reem island", "reem island", "reem"),
    "Arabian Ranches": ("arabian ranches",),
    "Business Bay": ("business bay",),
    "Downtown Dubai": ("downtown dubai", "downtown"),
    "Dubai Hills Estate": ("dubai hills estate", "dubai hills"),
    "Dubai Marina": ("dubai marina", "the marina", "marina"),
    "Jumeirah Golf Estates": ("jumeirah golf estates", "jge"),
    "Jumeirah Lake Towers": ("jumeirah lake towers", "jlt"),
    "Jumeirah Village Circle": ("jumeirah village circle", "jvc"),
    "Khalifa City": ("khalifa city",),
    "Mirdif": ("mirdif",),
    "Saadiyat Island": ("saadiyat island", "saadiyat"),
    "Town Square": ("town square",),
    "Yas Island": ("yas island", "yas"),
}

TRANSLITERATIONS: tuple[tuple[str, str], ...] = ((r"\bjumeira\b", "jumeirah"),)
