"""The one text document per listing, read by BM25 now and by the embedding model later.

The format is fixed before any scored run (research D3). Changing it changes every result.
"""

from typing import Any


def listing_text(row: dict[str, Any]) -> str:
    """Return the listing's text in the fixed format, with single spaces and no trailing space."""
    is_sale = row["listing_type"] == "sale"
    if is_sale:
        price_phrase = f"Price: AED {_required(row, 'price_aed')}"
    else:
        price_phrase = f"Annual rent: AED {_required(row, 'annual_rent_aed')}"
    furnishing = row["furnishing"][:1].upper() + row["furnishing"][1:]
    sale_or_rent = "For sale" if is_sale else "For rent"
    return (
        f"{row['description']} {sale_or_rent}. {furnishing}. {price_phrase}. "
        f"{row['size_sqft']} sq ft. Status: {row['status']}."
    )


def _required(row: dict[str, Any], key: str) -> int:
    value = row[key]
    if value is None:
        raise ValueError(f"listing {row['listing_id']} has no {key}")
    return value
