"""Write every invented listing's stored fields to a CSV for the owner's labelling.

The sheet holds stored fields only, never any configuration's results, so the labels do not depend
on any system being compared (research D20, C15). The owner records in each question's ``notes``
how its expected IDs were found (research D20). The rows are shuffled with a recorded seed, because
plan section 3's label protocol asks for a randomised listing order while labelling (research D20;
Q15 found large order effects in some sources). The shuffle does not by itself remove order effects.
The default output path is ``.tmp/labelling-sheet.csv``, which Git ignores. Run
``python -m src.label_sheet --seed N``.
"""

import argparse
import csv
import random
from pathlib import Path

from src.listings import REPO_ROOT, read_listings

COLUMNS = (
    "listing_id",
    "listing_type",
    "property_type",
    "bedrooms",
    "building",
    "community",
    "price_aed",
    "annual_rent_aed",
    "size_sqft",
    "furnishing",
    "status",
    "stale",
    "amenities",
    "description",
)


def write_sheet(path: Path, seed: int) -> int:
    rows = read_listings()
    random.Random(seed).shuffle(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("order", *COLUMNS))
        for order, row in enumerate(rows, start=1):
            values = ["; ".join(row[c]) if c == "amenities" else row[c] for c in COLUMNS]
            writer.writerow((order, *values))
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description="Write the shuffled labelling sheet.")
    cli.add_argument(
        "--seed", type=int, required=True, help="record this seed in your labelling notes"
    )
    cli.add_argument("--out", type=Path, default=REPO_ROOT / ".tmp" / "labelling-sheet.csv")
    args = cli.parse_args(argv)
    count = write_sheet(args.out, args.seed)
    print(f"wrote {count} invented listings to {args.out} in the order of seed {args.seed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
