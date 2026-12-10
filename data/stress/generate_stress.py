"""Generate the stress slice: 300 queries built from templates, with expected sets from listings.

The slice is invented and generated from templates. It is not the owner's question set, and it is
labelled "generated from templates" wherever it appears. Run it from the repository root with
``.venv/Scripts/python.exe -m data.stress.generate_stress``. The output depends only on the listings
file, ``templates.json``, ``query_aliases.json`` and ``STRESS_SEED``, so two runs give the same
bytes.
"""

import argparse
import csv
import hashlib
import json
import random
from pathlib import Path

STRESS_SEED = 20261211
N_VALUES = (1, 2, 3)
PER_N = 100
MAX_DRAWS_PER_N = 200_000
EXPECTED_MIN = 1
EXPECTED_MAX = 10
COMMUNITY_PROBABILITY = 0.5
FRAME_COUNT = 6
LABEL = "generated from templates; invented"
NOTICE = (
    "INVENTED. Generated from templates by data/stress/generate_stress.py. This is not the "
    "owner's question set, which lives in data/questions/."
)
RULE = (
    "Draw n distinct amenities from the sorted amenity vocabulary (n = 1, 2, then 3), sorted. With "
    "probability 0.5 also draw one community from the sorted distinct communities in the listings. "
    "The expected set is every listing, stale or not, whose amenities include all the drawn "
    "amenities and whose community matches when one is drawn, as sorted listing ids. A draw is "
    "kept only if its expected set has 1 to 10 listings and no kept query has the same amenities "
    "and community. Kept queries are 100 per n, and a run that does not reach 100 within 200,000 "
    "draws for one n stops with an error. Each kept query is then rendered in order: one frame is "
    "chosen at random, then one query alias is chosen for each amenity, and the amenity phrases "
    "are joined as a, a and b, or a, b and c. The community part is the community suffix with the "
    "community name, or empty. Expected sets are computed from the stored listings, so a stale "
    "listing counts as a match like any other. Because of the cap of 10, every single-amenity "
    "query carries a community, since each amenity alone matches 30 to 78 listings."
)
CSV_COLUMNS = [
    "query_id",
    "query",
    "n_amenities",
    "amenities",
    "community",
    "expected_listing_ids",
    "label",
]

STRESS_DIR = Path(__file__).resolve().parent
LISTINGS_DIR = STRESS_DIR.parent / "listings"
LISTINGS_PATH = LISTINGS_DIR / "listings.jsonl"
LISTINGS_MANIFEST_PATH = LISTINGS_DIR / "MANIFEST.json"
TEMPLATES_PATH = STRESS_DIR / "templates.json"
ALIASES_PATH = STRESS_DIR / "query_aliases.json"
CSV_NAME = "stress_slice.csv"
MANIFEST_NAME = "MANIFEST.json"
GENERATOR = "data/stress/generate_stress.py"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_listings() -> tuple[list[dict], list[str], str]:
    """Return the listings, the sorted amenity vocabulary and the listings file hash.

    The file's SHA-256 must match the listings manifest, or the run stops.
    """
    raw = LISTINGS_PATH.read_bytes()
    digest = sha256_bytes(raw)
    listings_manifest = json.loads(LISTINGS_MANIFEST_PATH.read_text(encoding="utf-8"))
    if digest != listings_manifest["sha256"]:
        raise RuntimeError(
            f"listings.jsonl hash {digest} does not match MANIFEST.json "
            f"{listings_manifest['sha256']}"
        )
    lines = raw.decode("utf-8").split("\n")
    rows = [json.loads(line) for line in lines[1:] if line.strip()]
    vocabulary = sorted(listings_manifest["amenity_vocabulary"])
    return rows, vocabulary, digest


def expected_ids(rows: list[dict], amenities: list[str], community: str | None) -> list[str]:
    """Sorted ids of every listing that has all the amenities and the community, when one is set."""
    return sorted(
        row["listing_id"]
        for row in rows
        if all(amenity in row["amenities"] for amenity in amenities)
        and (community is None or row["community"] == community)
    )


def draw_kept(
    n: int,
    rng: random.Random,
    rows: list[dict],
    vocabulary: list[str],
    communities: list[str],
) -> tuple[list[dict], int]:
    """Draw until 100 queries with n amenities are kept. Return them and the number of draws."""
    kept: list[dict] = []
    seen: set[tuple[tuple[str, ...], str | None]] = set()
    draws = 0
    while len(kept) < PER_N:
        if draws >= MAX_DRAWS_PER_N:
            raise RuntimeError(
                f"n={n}: {len(kept)} kept after {MAX_DRAWS_PER_N} draws, expected {PER_N}"
            )
        draws += 1
        amenities = sorted(rng.sample(vocabulary, n))
        community: str | None = None
        if rng.random() < COMMUNITY_PROBABILITY:
            community = rng.choice(communities)
        ids = expected_ids(rows, amenities, community)
        key = (tuple(amenities), community)
        if not EXPECTED_MIN <= len(ids) <= EXPECTED_MAX or key in seen:
            continue
        seen.add(key)
        kept.append({"n": n, "amenities": amenities, "community": community, "expected": ids})
    return kept, draws


def join_phrases(phrases: list[str]) -> str:
    """Join as "a", "a and b", or "a, b and c"."""
    if len(phrases) == 1:
        return phrases[0]
    return ", ".join(phrases[:-1]) + " and " + phrases[-1]


def render_queries(
    kept: list[dict],
    rng: random.Random,
    frames: list[str],
    aliases: dict[str, list[str]],
    suffix: str,
) -> list[dict]:
    """Render each kept query in order, with query ids S-0001 onwards."""
    queries = []
    for index, item in enumerate(kept, start=1):
        frame = rng.choice(frames)
        phrases = [rng.choice(aliases[amenity]) for amenity in item["amenities"]]
        community = item["community"]
        community_part = suffix.format(community=community) if community else ""
        text = frame.format(amenities=join_phrases(phrases), community_part=community_part)
        queries.append(
            {
                "query_id": f"S-{index:04d}",
                "query": text,
                "n_amenities": item["n"],
                "amenities": item["amenities"],
                "community": community or "",
                "expected": item["expected"],
            }
        )
    return queries


def load_templates() -> tuple[bytes, dict]:
    raw = TEMPLATES_PATH.read_bytes()
    templates = json.loads(raw.decode("utf-8"))
    frames = templates["frames"]
    if len(frames) != FRAME_COUNT:
        raise ValueError(f"templates.json needs {FRAME_COUNT} frames, found {len(frames)}")
    for frame in frames:
        if "{amenities}" not in frame or "{community_part}" not in frame:
            raise ValueError(f"frame lacks a placeholder: {frame!r}")
    return raw, templates


def build(out_dir: Path) -> dict:
    """Generate the slice into ``out_dir`` and return the manifest that was written."""
    rows, vocabulary, listings_digest = load_listings()
    templates_raw, templates = load_templates()
    aliases_raw = ALIASES_PATH.read_bytes()
    aliases = json.loads(aliases_raw.decode("utf-8"))["aliases"]
    if sorted(aliases) != vocabulary:
        raise ValueError("query_aliases.json keys do not match the amenity vocabulary")
    communities = sorted({row["community"] for row in rows})

    rng = random.Random(STRESS_SEED)
    kept: list[dict] = []
    draws_per_n: dict[str, int] = {}
    for n in N_VALUES:
        n_kept, draws = draw_kept(n, rng, rows, vocabulary, communities)
        kept.extend(n_kept)
        draws_per_n[str(n)] = draws
    queries = render_queries(kept, rng, templates["frames"], aliases, templates["community_suffix"])

    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / CSV_NAME
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(CSV_COLUMNS)
        for query in queries:
            writer.writerow(
                [
                    query["query_id"],
                    query["query"],
                    query["n_amenities"],
                    ";".join(query["amenities"]),
                    query["community"],
                    ";".join(query["expected"]),
                    LABEL,
                ]
            )
    csv_digest = sha256_bytes(csv_path.read_bytes())

    per_n_community = {}
    for n in N_VALUES:
        with_community = sum(1 for q in queries if q["n_amenities"] == n and q["community"])
        per_n_community[str(n)] = {
            "with_community": with_community,
            "without_community": PER_N - with_community,
        }
    with_total = sum(1 for q in queries if q["community"])
    manifest = {
        "notice": NOTICE,
        "label": LABEL,
        "invented": True,
        "generator": GENERATOR,
        "seed": STRESS_SEED,
        "rule": RULE,
        "rows": len(queries),
        "counts_per_n": {str(n): PER_N for n in N_VALUES},
        "draws_per_n": draws_per_n,
        "counts_with_and_without_community": {
            "with_community": with_total,
            "without_community": len(queries) - with_total,
            "per_n": per_n_community,
        },
        "sha256": {
            "listings.jsonl": listings_digest,
            "templates.json": sha256_bytes(templates_raw),
            "query_aliases.json": sha256_bytes(aliases_raw),
            "stress_slice.csv": csv_digest,
        },
    }
    manifest_path = out_dir / MANIFEST_NAME
    with manifest_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate the invented stress slice, built from templates."
    )
    parser.add_argument("--out", type=Path, default=STRESS_DIR, help="output folder")
    args = parser.parse_args(argv)
    manifest = build(args.out)
    print(f"rows={manifest['rows']} sha256_csv={manifest['sha256']['stress_slice.csv']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
