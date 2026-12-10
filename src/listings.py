"""Read the committed invented listings and check them against their manifest.

Every listing is invented by data/generate.py. The reader refuses a file whose SHA-256 differs from
the manifest, and any row that is not marked invented or does not have the generator's 16 keys.
"""

import hashlib
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
LISTINGS_PATH = REPO_ROOT / "data" / "listings" / "listings.jsonl"
MANIFEST_PATH = REPO_ROOT / "data" / "listings" / "MANIFEST.json"
EXPECTED_KEYS: tuple[str, ...] = (
    "listing_id",
    "listing_type",
    "community",
    "building",
    "property_type",
    "bedrooms",
    "price_aed",
    "annual_rent_aed",
    "size_sqft",
    "furnishing",
    "amenities",
    "description",
    "available_from",
    "status",
    "stale",
    "invented",
)


def read_listings(
    path: Path = LISTINGS_PATH, manifest_path: Path = MANIFEST_PATH
) -> list[dict[str, Any]]:
    """Return the listing rows in file order, after checking the file against its manifest.

    Raises ValueError when the file's SHA-256 differs from the manifest's, when line 1 is not the
    notice object, or when a row lacks the expected keys or is not marked invented.
    """
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if digest != manifest["sha256"]:
        raise ValueError(
            f"{path.name} SHA-256 {digest} does not match the manifest {manifest['sha256']}"
        )
    lines = raw.decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    notice = json.loads(lines[0])
    if not isinstance(notice, dict) or "notice" not in notice or notice.get("invented") is not True:
        raise ValueError("line 1 is not the generator's notice object marked invented")
    rows: list[dict[str, Any]] = []
    for line in lines[1:]:
        row = json.loads(line)
        listing_id = row.get("listing_id", "<no listing_id>") if isinstance(row, dict) else row
        if not isinstance(row, dict) or set(row) != set(EXPECTED_KEYS):
            raise ValueError(f"listing {listing_id} does not have exactly the expected keys")
        if row["invented"] is not True:
            raise ValueError(f"listing {listing_id} is not marked invented")
        rows.append(row)
    return rows
